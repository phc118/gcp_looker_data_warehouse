# Cloud Functions - load

## Introduction

- This function is a function that is executed through Cloud Function, 
  and contains the contents for uploading JSON and CSV files in GCS to BigQuery.

## Cloud Function Trigger

- When a file is created in a specific bucket (02-transform) in GCS, the cloud function is executed.


## Data source & information of data

1. Information about the updated bucket and file name is delivered as an event, 
   and it is set by receiving it from main.py to the main function.

2. And the information about the table that 
   needs to be uploaded is set by getting the information in the Firestore Document.

3. After that, pass the BigQuery table information and GCS URI to GCS and pass it 
   to the upload_blob_from_gcs function to update BigQuery.
   (At this time, try again after 5 seconds in case it fails due to the BigQuery rateLimitExceeded issue.)
