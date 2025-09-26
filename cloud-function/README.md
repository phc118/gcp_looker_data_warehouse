# Cloud Functions - Overall Summary

This Github projects will use a combination of VM (Ubuntu server) and Cloud Functions.  

## Introduction 

This page describes how Cloud Functions are used as overall part of LGE GCP project for data conslidation. 

## ETL Usage 

### Extraction
- API data extraction is mostly handled by "datasources/" section of github project. 
- API data extraction mostly runs on a VM due to the various time required to download API data. 
- In the futue, the API data extraction code may be migrated to Cloud Function (each API source has it's own folder)
- Cloud functions are not involved in data extraction.

### Transform
- Main Transformation is handlined by Cloud Functions in "transform/" folder 
- The transform/ folder is related to manual upload.
- Manual upload goes through each conversion process in the transform/ folder and moves to the load folder.
- Data coming through the API is processed up to Transform, and only the Load stage is processed as a Cloud Function.

### Load to BigQuery
- The Load to BigQuery is handled by "load/" section of github project. 
- All data must be stored in JSON format of "NEWLINE_DELIMITED_JSON".

## Deployment

- All cloud functions refer to the develop branch of Cloud Source Repositories.
  (For example, the Load function is refer to pj-lge-c-dashboard-dev/client-lge-gcp-looker/develop/cloud-function/load/,
  and New plantopia transform function is refer to pj-lge-c-dashboard-dev/client-lge-gcp-looker/develop/cloud-function/transform/newplantopia/)

## Misc

Lorem ipsum 

