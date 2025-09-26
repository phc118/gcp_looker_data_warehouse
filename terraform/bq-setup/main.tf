#--------------------------------------------------------------
# GCP Provider
#--------------------------------------------------------------

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "4.25.0"
    }
  }
}

provider "google" {
  project     = var.project
  region      = var.region
}

resource "google_bigquery_dataset" "events_dataset" {
  dataset_id                  = "0101_lge_gmp_cm"
  friendly_name               = "LGE GMP CM"
  description                 = "GMP Campaign Manager"
  location                    = "ap-northeast3"
}

