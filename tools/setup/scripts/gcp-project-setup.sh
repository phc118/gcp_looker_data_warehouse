#!/bin/bash
## (1) Create GCS buckets - for MM deployment
## (1) Create GCS buckets - for ETL

## (2) Create BQ dataset - sample dataset, other dataset via Terraform
## (3) Create IAM service accounts

# GCP_ENV=dev or GCP_ENV=prod

echo "GCP_ENV=${GCP_ENV}"
echo "GCP_REGION=${GCP_REGION}"
echo "GCP_PROJECT_ID=${GCP_PROJECT_ID}"

sleep 2

error_count=0

if [[ -z "${GCP_PROJECT_ID}" ]]; then
  echo "GCP_PROJECT_ID is NOT SET, please set GCP project id"
  error_count=error_count+1
fi
if [[ -z "${GCP_REGION}" ]]; then
  echo "$GCP_REGION is NOT SET, please set gcp region"
  error_count=error_count+1
fi

SOURCE=${BASH_SOURCE[0]}
while [ -L "$SOURCE" ]; do # resolve $SOURCE until the file is no longer a symlink
  DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )
  SOURCE=$(readlink "$SOURCE")
  [[ $SOURCE != /* ]] && SOURCE=$DIR/$SOURCE # if $SOURCE was a relative symlink, we need to resolve it relative to the path where the symlink file was located
done
DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )

PYTHON=python3
SCRIPT_HOME=$DIR
echo $SCRIPT_HOME

sleep 5

BASENAME='gcp_project_setup'
NOWDT=`date +"%Y-%m-%d"`
NOWTS=`date +"%Y-%m-%d %T"`
LOGFILE=/tmp/$BASENAME.$NOWDT.log

print_info () {
  NOWDT=`date +"%Y-%m-%d %T"`
  echo "$NOWDT INFO  $1"
  echo "$NOWDT INFO  $1"  >> $LOGFILE
}

print_help () {
  echo "Usage: $0 GCP_PROJECT_ID ENVIRONMENT"
  echo "    ENVIRONMENT=(DEV|PROD)"
}

main_func () {

  # GCP_REGION
  ENVIRONMENT=$GCP_ENV

  GCP_PROJECT_ID=$GCP_PROJECT_ID

  echo $GCP_PROJECT_ID

  gcloud config set project $GCP_PROJECT_ID

  sleep 3

  #############################################
  # Creat local output folders
  #############################################


  #############################################
  # (1) GCS buckets - create bucket and sample file
  #############################################

  TMPFILE=/tmp/README.txt

  # 1.1 - deployment bucket
  COMPANY="lge"

  BUCKET_NAME="${COMPANY}-deploy-${GCP_PROJECT_ID}"
  echo $BUCKET_NAME

  echo "CMD: gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME"
  gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME

  echo "Created $BUCKET_NAME on $NOWDT" > $TMPFILE
  gsutil cp $TMPFILE gs://$BUCKET_NAME

  suffixArray=(
    '00-etl-archive'
    '02-transform-apisource'
    '02-transform-manual-flixmedia'
    '02-transform-manual-gmpusa'
    '02-transform-manual-concentrix'
    '02-transform-manual-memberadmin'
    '02-transform-adobe'
    '03-load-apisource'
    '03-load-manual'
    '03-load-adobe'
    '03-load-all'
  )

  for suffix in ${suffixArray[@]}; do

    BUCKET_NAME="${COMPANY}-${suffix}-${GCP_ENV}"
    gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME

    echo "Created $BUCKET_NAME on $NOWDT"

    echo "Created $BUCKET_NAME on $NOWDT" > $TMPFILE
    gsutil cp $TMPFILE gs://$BUCKET_NAME
    
  done

  # 1.2 - ETL bucket - for ETL tools, input, output

  # echo "CMD: gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME"
  # gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME

  # echo "Created $BUCKET_NAME on $NOWDT" > $TMPFILE
  # gsutil cp $TMPFILE gs://$BUCKET_NAME

  #############################################
  # (2) BQ datasets
  #############################################
  bq --location=$GCP_REGION mk -d \
  --description "LG Sample Dataset 00" \
  0000_sample_dataset_01

  #############################################
  # (3) IAM Service Accounts
  #############################################

  # VM service account
  # Terraform service account
  # Cloud Function - Facebook ETL

  SVCACCOUNTDOMAIN="${GCP_PROJECT_ID}.iam.gserviceaccount.com"
  SVCACCOUNT="$SVCACCOUNTPREFIX@$SVCACCOUNTDOMAIN"

  SVCACCOUNTPREFIX="{COMPANY}-vm-etl-svc-account"
  # gcloud iam service-accounts create ${SVCACCOUNTPREFIX} --display-name="VM service account 01"
  # gcloud projects add-iam-policy-binding $GCP_PROJECT_ID --member="serviceAccount:$SVCACCOUNTPREFIX@$SVCACCOUNTDOMAIN" --role='roles/editor'

  SVCACCOUNTPREFIX="{COMPANY}-terraform-svc-account"
  # gcloud iam service-accounts create ${SVCACCOUNTPREFIX} --display-name="Terraform Service Account"
  # gcloud projects add-iam-policy-binding $GCP_PROJECT_ID --member="serviceAccount:$SVCACCOUNTPREFIX@$SVCACCOUNTDOMAIN" --role='roles/editor'

  SVCACCOUNTPREFIX="{COMPANY}-cf-etl-svc-account"
  # gcloud iam service-accounts create ${SVCACCOUNTPREFIX} --display-name="Cloud Function ETL Service Account"
  # gcloud projects add-iam-policy-binding $GCP_PROJECT_ID --member="serviceAccount:$SVCACCOUNTPREFIX@$SVCACCOUNTDOMAIN" --role='roles/editor'

}

main_func "$@"

print_info "END $BASENAME"
