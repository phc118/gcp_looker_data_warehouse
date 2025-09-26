#!/bin/bash

#
# This script is to prepare GCP resources for Terraform operation
#  - IAM service account plus JSON key
#  - GCS bucket for Terraform state files
#

THISGCPREGION="us-central1"

if [ -z ${GCPREGION+x} ];
then
  THISGCPREGION="us-central1"
else
  THISGCPREGION=$GCPREGION
fi

BASENAME='tf_setup'
NOWDT=`date +"%Y-%m-%d"`
NOWTS=`date +"%Y-%m-%d %T"`
LOGFILE=/tmp/$BASENAME.$NOWDT.log

print_info () {
  NOWDT=`date +"%Y-%m-%d %T"`
  echo "$NOWDT INFO  $1"
  echo "$NOWDT INFO  $1"  >> $LOGFILE
}

print_help () {
  echo "Usage: $0 PROJECT_ID ENVIRONMENT"
  echo "    ENVIRONMENT=(DEV|PROD)"
}

main_func () {

  PROJECT_ID=$1
  ENVIRONMENT=$2

  print_info "BEGIN tf_setup"

  HAS_ERROR=0

  regex="[a-zA-Z]+"
  FOUND=0
  if [[ $PROJECT_ID =~ $regex ]]
  then
      echo "PROJECT_ID matched"

      for project in  $(gcloud projects list --format="value(projectId)")
      do
        echo "Real ProjectId:  $project"
        if [ "$PROJECT_ID" = "$project" ];
        then
          FOUND=1
          echo "FOUND Matching Project"
        fi
      done
  else
      echo "PROJECT_ID didn't match!"
      HAS_ERROR=HAS_ERROR+1
  fi

  regex="^(dev|prod)$"
  if [[ $ENVIRONMENT =~ $regex ]]
  then
      echo "ENVIRONMENT matched"
  else
      echo "ENVIRONMENT didn't match!"
      HAS_ERROR=$HAS_ERROR+1
  fi


  ###############################################
  # (2) Execute creation
  ###############################################

  # 2.1 - Created GCP resources required for Terraform to run

  if [[ $HAS_ERROR -eq 0 ]]
  then
    BUCKET_NAME="tf-state-${PROJECT_ID}"

    export PREFIX="terraform-svc-account"
    export BUCKET_NAME="tf-state-${PROJECT_ID}"

    export SVCACCOUNTKEYJSON="${PREFIX}-${PROJECT_ID}.json"

    echo "PROJECT_ID=${PROJECT_ID}"
    echo "BUCKET_NAME=${BUCKET_NAME}"
    echo "SVCACCOUNTKEYJSON=${SVCACCOUNTKEYJSON}"

    SVCACCOUNTDOMAIN="${PROJECT_ID}.iam.gserviceaccount.com"

    print_info "GCS: create storage bucket for Terraform State"

    gsutil mb -p $PROJECT_ID -l $THISGCPREGION gs://$BUCKET_NAME
    gsutil versioning set on gs://$BUCKET_NAME

    mkdir dev
    mkdir prod
    echo "# README" > dev/README.txt
    echo "# README" > prod/README.txt


    print_info "IAM Service Account: create Service Account for Terraform"

    gcloud iam service-accounts create ${PREFIX} --display-name="Terraform Service Account"

    print_info "IAM Service Account: policy binding for Terraform Service Account"

    gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$PREFIX@$SVCACCOUNTDOMAIN" --role='roles/editor'

    print_info "IAM Service Account: create key for Terraform Service Account"

    gcloud iam service-accounts keys create $SVCACCOUNTKEYJSON --iam-account="$PREFIX@$SVCACCOUNTDOMAIN"

  else
    echo "Too many errors"
    return
  fi
}

NUMARGS=$#

if [[ $NUMARGS -ne 2 ]]
then
  print_help
else
  main_func "$@"
fi

print_info "END tf_setup"
