#--------------------------------------------------------------
# Backend - GCS bucket
#--------------------------------------------------------------

terraform {
  backend "gcs" {
    bucket      = "tf-state-pj-lge-c-dashboard-dev"
    prefix  = "terraform/dev"
  }
}
