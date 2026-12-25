# Dokku deployment guide

Dokku runs on a Linux server/VM. Use a fresh Ubuntu LTS VM with SSH access. The exact install command can change; follow the official installation instructions at https://dokku.com/docs/getting-started/installation/.

## 1. On your Mac

```bash
brew install --cask multipass
ssh-keygen -t ed25519 -C "your.name@mail.ru"
multipass launch --name dokku-vm --cpus 2 --memory 4G --disk 20G
multipass info dokku-vm
```

Copy the public key to the VM and install Dokku following the official Ubuntu instructions. Dokku's installer must be run on the Linux VM, not on macOS. Configure Dokku's public key:

```bash
multipass exec dokku-vm -- bash -lc 'sudo dokku ssh-keys:add admin'
```

The command above expects the public key to be available in the VM; copy `~/.ssh/id_ed25519.pub` into the VM first or add it through Dokku's documented SSH-key procedure. Do not copy your private key.

## 2. On the Dokku VM

Install the Redis and PostgreSQL plugins using their current official plugin instructions. Then create app and services:

```bash
dokku apps:create devops-demo
dokku redis:create devops-demo-redis
dokku redis:link devops-demo-redis devops-demo
dokku postgres:create devops-demo-db
dokku postgres:link devops-demo-db devops-demo
```

The plugin commands may require plugin installation first. Verify with `dokku plugin:list` and `dokku apps:list`.

## 3. Deploy the application

The demo's Dockerfile is in `../app`. Dokku supports Dockerfile-based deployments. Create a Git remote from your Mac:

```bash
cd ../app
git init
git add .
git commit -m "Initial Dokku deployment"
git branch -M master
git remote add dokku dokku@<VM_IP>:devops-demo
git push dokku master
# If deploying via a buildpack/Procfile, scale both process types:
dokku ps:scale devops-demo web=1 worker=1
```

Set a hostname/domain and TLS according to the official Dokku docs. If using Multipass, use its VM IP for a local test; public DNS/TLS requires a reachable public host.

## 4. Verify

```bash
dokku apps:list
dokku ps:report devops-demo
dokku logs devops-demo --tail
curl http://<APP_HOST>/health
```

Capture the app response and `ps:report` output for submission. Do not claim the app is deployed until these checks succeed.
