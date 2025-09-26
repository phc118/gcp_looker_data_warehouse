#--------------------------------------------------------------
# Variables - for service account creation
#--------------------------------------------------------------

variable "project_id" {
  default = "se-korea-sandbox"
}

variable "region" {
  default = "asia-northeast3"
}

variable "dataset" {
    default = "suro_test"
}

variable "json-gcp-credential" {
    type = string
    default = "../credentials.json"
}

variable "runtime" {
    default = "python39"
}

variable "max_instances" {
    default = 3000
}

variable "service_account_email" {
    default = "suro-test@se-korea-sandbox.iam.gserviceaccount.com"
} 

variable "available_memory_mb" {
    default = 8192
}
variable "entry_point" {
    default = "main"
}

variable "datasource" {
    default = "flixmedia"
}