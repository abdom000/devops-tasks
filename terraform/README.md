# Terraform / Yandex Cloud starter (optional; practical task not confirmed)

The lecture introduces IaC and shows the Yandex Cloud provider and `yandex_compute_instance`. This folder is a minimal starter aligned with that material, not a reconstruction of the separate Homework PDF.

Prerequisites: Terraform, Yandex Cloud CLI, an initialized cloud profile, a cloud folder, a network and subnet. Review all settings and billing before applying.

```bash
terraform init
terraform fmt -check
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
```

Destroy billable resources when finished:

```bash
terraform destroy
```

Never commit `terraform.tfstate`, `.tfvars`, cloud credentials or private keys.
