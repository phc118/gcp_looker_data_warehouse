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
  region = var.region
  project = var.project_id
}

# ----------------------------------------------------------------------------------------------------------------------
#  Cloud Storage Zip file path
# ----------------------------------------------------------------------------------------------------------------------


resource "google_storage_bucket_object" "archive" {
  name                  = "concentrix.zip"
  bucket                = var.dataset
  source                = "concentrix.zip"
}

resource "google_storage_bucket_object" "archive2" {
  name                  = "flixmedia.zip"
  bucket                = var.dataset
  source                = "flixmedia.zip"
}

resource "google_storage_bucket_object" "archive3" {
  name                  = "gmpusa.zip"
  bucket                = var.dataset
  source                = "gmpusa.zip"
}

resource "google_storage_bucket_object" "archive4" {
  name                  = "memberadmin.zip"
  bucket                = var.dataset
  source                = "memberadmin.zip"
}


# ----------------------------------------------------------------------------------------------------------------------
#  Make Cloud Function
# ----------------------------------------------------------------------------------------------------------------------


resource "google_cloudfunctions_function" "function" {
  name                  = "transform_concentrix"
  description           = "transform_concentrix"
  runtime               = var.runtime
  entry_point           = var.entry_point
  region                = var.region
  max_instances         = var.max_instances
  service_account_email = var.service_account_email
  available_memory_mb   = var.available_memory_mb
  source_archive_bucket = var.dataset
  source_archive_object = google_storage_bucket_object.archive.name
  timeout               = 540
  event_trigger {
    event_type = "google.storage.object.finalize"
    resource   = "01-extract"
  }
}

resource "google_cloudfunctions_function" "function2" {
  name                  = "transform_flixmedia"
  description           = "transform_flixmedia"
  runtime               = var.runtime
  entry_point           = var.entry_point
  region                = var.region
  max_instances         = var.max_instances
  service_account_email = var.service_account_email
  available_memory_mb   = var.available_memory_mb
  source_archive_bucket = var.dataset


  source_archive_object = google_storage_bucket_object.archive2.name
  timeout               = 540
  event_trigger {
    event_type = "google.storage.object.finalize"
    resource   = "01-extract"
  }
}

resource "google_cloudfunctions_function" "function3" {
  name                  = "transform_gmpusa"
  description           = "transform_gmpusa"
  runtime               = var.runtime
  entry_point           = var.entry_point
  region                = var.region
  max_instances         = var.max_instances
  service_account_email = var.service_account_email
  available_memory_mb   = var.available_memory_mb
  source_archive_bucket = var.dataset


  source_archive_object = google_storage_bucket_object.archive3.name
  timeout               = 540
  event_trigger {
    event_type = "google.storage.object.finalize"
    resource   = "01-extract"
  }
}

resource "google_cloudfunctions_function" "function4" {
  name                  = "transform_memberadmin"
  description           = "transform_memberadmin"
  runtime               = var.runtime
  entry_point           = var.entry_point
  region                = var.region
  max_instances         = var.max_instances
  service_account_email = var.service_account_email
  available_memory_mb   = var.available_memory_mb
  source_archive_bucket = var.dataset
  source_archive_object = google_storage_bucket_object.archive4.name
  timeout               = 540
  event_trigger {
    event_type = "google.storage.object.finalize"
    resource   = "01-extract"
  }
}