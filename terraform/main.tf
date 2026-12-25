provider "yandex" {
  folder_id = var.folder_id
  zone      = var.zone
}

resource "yandex_compute_instance" "demo" {
  name        = "devops-iac-demo"
  platform_id = "standard-v3"

  resources {
    cores  = 2
    memory = 2
  }

  boot_disk {
    initialize_params {
      image_id = "fd8vmcue7aajpmeo6h3r"
      size     = 20
    }
  }

  network_interface {
    subnet_id = var.subnet_id
    nat       = true
  }

  metadata = {
    ssh-keys = "ubuntu:${var.ssh_public_key}"
  }
}
