import json, logging, os, time, uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, make_asgi_app
from redis import Redis
from celery import Celery
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger('devops-demo')
resource = Resource.create({'service.name': os.getenv('OTEL_SERVICE_NAME','devops-demo-api')})
provider = TracerProvider(resource=resource)
endpoint = os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT')
if endpoint:
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True)))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)

REQUESTS = Counter('demo_http_requests_total','Total HTTP requests',['method','path'])
WORK_SECONDS = Histogram('demo_work_seconds','Duration of demo work')
redis_url = os.getenv('REDIS_URL','redis://localhost:6379/0')
celery_app = Celery('demo', broker=redis_url, backend=redis_url)

app = FastAPI(title='DevOps Assignment Demo', version='1.0.0')
app.mount('/metrics', make_asgi_app())
FastAPIInstrumentor.instrument_app(app)

class TaskRequest(BaseModel):
    seconds: int = Field(default=2, ge=1, le=10)

@celery_app.task(bind=True)
def run_demo_task(self, seconds: int):
    time.sleep(seconds)
    return {'status':'completed','seconds':seconds}

@app.middleware('http')
async def metrics_middleware(request, call_next):
    start=time.perf_counter()
    response=await call_next(request)
    REQUESTS.labels(request.method, request.url.path).inc()
    WORK_SECONDS.observe(time.perf_counter()-start)
    logger.info(json.dumps({'event':'http_request','method':request.method,'path':request.url.path,'status':response.status_code}))
    return response

@app.get('/')
def root():
    with tracer.start_as_current_span('root-handler'):
        return {'message':'DevOps demo application is running'}

@app.get('/health')
def health():
    checks={}
    try:
        Redis.from_url(redis_url).ping(); checks['redis']='ok'
    except Exception as exc:
        checks['redis']=f'error: {type(exc).__name__}'
    db_url=os.getenv('DATABASE_URL')
    if db_url:
        try:
            import psycopg
            with psycopg.connect(db_url, connect_timeout=2) as conn:
                conn.execute('SELECT 1')
            checks['postgres']='ok'
        except Exception as exc:
            checks['postgres']=f'error: {type(exc).__name__}'
    return {'status':'ok' if all(v=='ok' for v in checks.values()) else 'degraded','checks':checks}

@app.post('/tasks', status_code=202)
def create_task(payload: TaskRequest):
    task=run_demo_task.delay(payload.seconds)
    logger.info(json.dumps({'event':'task_submitted','task_id':task.id}))
    return {'task_id':task.id,'status':'submitted'}

@app.get('/tasks/{task_id}')
def get_task(task_id: str):
    result=celery_app.AsyncResult(task_id)
    response={'task_id':task_id,'state':result.state}
    if result.successful(): response['result']=result.result
    elif result.failed(): response['error']='Task failed; inspect worker logs.'
    return response
