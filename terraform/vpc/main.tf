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
  credentials = file("${var.json-gcp-credential}")
  region = "${var.region}"
  project     = "${var.project}"
}

module "network" {
  source  = "terraform-google-modules/network/google"
  version = "5.1.0"

  network_name = "terraform-vpc-network"
  project_id   = var.project

  subnets = [
    {
      subnet_name   = "subnet-${terraform.workspace}-kr"
      subnet_ip     = var.cidr_sub_kr
      subnet_region = "asia-northeast3"
      description   = "DEV Subnet - Korea"
    },
    {
      subnet_name   = "subnet-${terraform.workspace}-us1"
      subnet_ip     = var.cidr_sub_us01
      subnet_region = "us-central1"
      description   = "DEV Subnet - US Central 1"
    }
  ]
}



module "network_routes" {
  source       = "terraform-google-modules/network/google/modules/routes"
  version      = "5.1.0"
  network_name = module.network.network_name
  project_id   = var.project

  routes = [
    {
      name              = "vpc-tf-egress-internet"
      description       = "route through IGW to access internet"
      destination_range = "0.0.0.0/0"
      tags              = "egress-inet"
      next_hop_internet = "true"
    }
  ]
}

