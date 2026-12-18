terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 8.12"
    }
  }
}

variable "projeto" { type = string }
variable "descricao" {
  type    = string
  default = "Alertas da Loja Aurora"
}

provider "google" {
  project = var.projeto
}

resource "google_bigquery_dataset" "alertas" {
  dataset_id  = "loja_alertas"
  location    = "US"
  description = var.descricao

  # O sandbox impõe 60 dias; declarar evita que o próximo plano acuse diferença
  default_table_expiration_ms     = 5184000000
  default_partition_expiration_ms = 5184000000
}
