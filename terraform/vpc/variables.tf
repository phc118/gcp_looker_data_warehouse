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

variable "json-gcp-credential" {
    type = string
    default = "test.json"
}

variable "cidr_vpc" {
  default = "10.1.0.0/16"
}

variable "cidr_sub_kr" {
  default = "10.1.4.0/22"
}

variable "cidr_sub_us01" {
  default = "10.1.8.0/22"
}
#--------------------------------------------------------------
