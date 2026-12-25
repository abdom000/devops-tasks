variable "folder_id" {
  type = string
}

variable "zone" {
  type    = string
  default = "ru-central1-a"
}

variable "subnet_id" {
  type = string
}

variable "ssh_public_key" {
  type        = string
  description = "SSH public key contents"
}
