# Cloud Functions - transform adobeanalytics

## Introduction

**Transform Script [`/client-lge-gcp-looker/cloud-function/transform/adobeanalytics`]**
- Triggered by the bucket event
  - Bucket: `[env]-etl-02-transform-adobe-dev`; where [env] is a prefix to denote an environment, eg. `lge` for production, `mmse` for sandbox

1. Decompress ingest file
  - Two type files to be expected:
    - Hit Data file:
      - eg. `01-lgesaen_YYYY-MM-DD.tsv.gz`
      - Contains a single file
    - Lookup files:
      - eg. `lgesaen_YYYY-MM-DD-lookup_data.tar.gz`
      - Contains multiple files

2. Transform the file data
  - All fields are transformed to load into BQ as string type.
  - Original files are of TSV so this keeps tabs as delimiter.
  - Hit Data file doesn’t include the header, but its header is separately defined at one of the lookup files, column_headers.tsv. Since this script is designed to execute one file at a time, we don’t merge the hit data file and the column headers file.
  - Excludes column_headers.tsv for the loading.

3. Change file name
  - In order to follow a common load script’s logic
 `___[bq_table_name]_YYYY-MM-DD.tsv`   (eg. `___01-lgesaen_YYYY-MM-DD.tsv`)
4. Store the file at the transform bucket
  - Bucket: `[env]-etl-03-load-adobe-dev`; where [env] is a prefix to denote an environment, eg. `lge` for production, `mmse` for sandbox


**Load Script [`/client-lge-gcp-looker/cloud-function/load`]**
- Triggered by the bucket event
  - Bucket: `[env]-etl-03-load-adobe-dev`; where [env] is a prefix to denote an environment, eg. `lge` for production, `mmse` for sandbox

- BQ tables
  - Assume empty tables are created with the schemas beforehand
  - Replace unsupported characters of field names, `'.'`,`'_'`,`'('`,`')'`,`' '`
  - Tables are partitioned by hour

1. Check if file extension is TSV

2. Load the data into BQ table
  - Upload a single file



## Deployment


## Misc
