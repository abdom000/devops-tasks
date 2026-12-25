output "instance_name" { value = yandex_compute_instance.demo.name }
output "external_ip" { value = yandex_compute_instance.demo.network_interface[0].nat_ip_address }
