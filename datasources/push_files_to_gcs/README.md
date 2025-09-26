# datasource files, extract, push, etc

## GCS buckets

### GCS - Load Bucket (03)

lge-etl-03-load-apisource-dev

    /apisource/02_transformed_data/DATASOURCEPREFIX/

- if file is uploaded here, a Cloud Function will trigger, pick up, and load to BQ
- after loading, the Cloud Function should delete the file

### GCS - archive Bucket (03)

lge-etl-00-etl-archive-dev

    /apisource/01_extracted_data/
    /apisource/02_transformed_data/

- For ETL, all stages of files should be copied here for archival history
- (1) raw extracted data file
- (2) transformed data file 
- any other relevant files


### Local VM foldes

    /datasources/DATASOURCEPREFIX/output
    /datasources/DATASOURCEPREFIX/output/transform

#### Common Folders - all dataource output consolidated here
    /output/
    /output/transform

#### After file is confirmed to have pushed to GCS

    output/03_pushed_to_gcs/

#### Local file archive - for debuggin

    output/archive/01_extracted_data/
    output/archive/02_transformed/


## cron

# 5 datasources for API data extraction
## "bing" as example.   bing, brightcove, edge, googlsearch, sprinklr 

crontab 

# korea is UTC + 9 
## 09:01 am KST,  is 00:01 UTC 
## 08:59 am KST,  is 23:59 UTC (previous day)

# for now,   01:00 am KST (later consider UTC)

# extraction - 1x a day,  01:00====

# What about environment variables? need to make sure .env is updated
# GCP_PROJECT_ID
# GCP_REGION
# GCP_ENV
export GCP_ENV=dev
export GCP_REGION=asia-northeast3
export GCP_PROJECT_ID=se-korea-sandbox

# . $HOME/client-lge-gcp-looker/.env

(1) 

01:00 python3 $HOME/client-lge-gcp-looker/datasources/bing/bing.py

(2)
02:00 python3 $HOME/client-lge-gcp-looker/datasources/bing/bing_transform.py

# does transform need to check the output file date?  

(3)

every 15 minutes  python - push_raw....py - run, check, move, stop.  

__END__

