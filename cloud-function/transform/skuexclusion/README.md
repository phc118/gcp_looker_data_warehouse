# Cloud Functions - skuexclusion transform

## Introduction

- This function uploads the changed file to the load bucket after changing the CSV contents to be uploaded to BigQuery 
  when a file named skuexclusion is ​​created in the transform Bucket in GCS.

## Cloud Function Trigger

- Execute a function when a file named skuexclusion is ​​created in the transform bucket


## Function procoess

1. Download the file in the form of a string from transform bucket. 

2. Remove missing values ​​such as nan, 
   and add file name information (category, source, date, account) and timestamp data. 

3. Upload the added or changed data to the load bucket.