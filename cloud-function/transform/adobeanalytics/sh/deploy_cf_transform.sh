#!/bin/sh

# proj=pj-lge-c-dashboard-dev
# src_home=/home/jun_sato/client-lge-gcp-looker/cloud-function/transform/adobeanalytics
# prex=lge
proj=se-korea-sandbox
src_home=/root/cloud-function/transform/adobeanalytics
prex=mmse

dep_dir=/tmp/deploy

if [ -d $dep_dir ]; then
  rm -r $dep_dir
fi
mkdir -p $dep_dir
cp -p ${src_home}/*.py ${dep_dir}/
cp -p ${src_home}/requirements.txt ${dep_dir}/

gcloud functions deploy ${prex}-etl-02-transform-adobe-dev-cf \
--project=${proj} \
--region=asia-northeast3 \
--trigger-bucket=${prex}-etl-02-transform-adobe-dev \
--runtime=python39 \
--entry-point=main \
--source=/tmp/deploy \
--memory=8192MB \
--timeout=540 \
--max-instances=3000
