#--------------------------------------------------------------
# Variables - for service account creation
#--------------------------------------------------------------

variable "project" {
  default = "pj-lge-c-dashboard-dev"
}

variable "region" {
  default = "asia-northeast3"
}

variable "json-gcp-credential" {
    type = string
    default = "test.json"
}

# -var "json-gcp-credential=test.json"

