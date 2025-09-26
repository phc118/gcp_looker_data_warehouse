#--------------------------------------------------------------
# Variables
#--------------------------------------------------------------

locals {
  // Client Configurable
  username = "aaron.ko@lge.com"
  is_sandbox = "false"
}

variable "project" {
  default = "pj-lge-c-dashboard-dev"
}

variable "region" {
  default = "asia-northeast3"
}

variable "zone"  {
  default = "asia-northeast3a"
}


# GCP authentication file
variable "gcp_auth_file" {
  type        = string
  description = "GCP authentication file"
}

variable "bucket-name" {
  type        = string
  description = "The name of the Google Storage Bucket to create"
}

variable "storage-class" {
  type        = string
  description = "The storage class of the Storage Bucket to create"
}