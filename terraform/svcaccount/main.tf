#--------------------------------------------------------------
# GCP Provider - IAM service account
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
  credentials = file("${var.json-gcp-credential}")
  region = "${var.region}"
  project     = "${var.project}"

}

resource "google_service_account" "service_account" {
  account_id   = "lge-edl-svc-account"
  display_name = "Service Account for LGE EDL team to copy data"
}

