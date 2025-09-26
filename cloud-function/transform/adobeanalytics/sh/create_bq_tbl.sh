#!/bin/sh

# proj=pj-lge-c-dashboard-dev
# scm_dir=/home/jun_sato/client-lge-gcp-looker/cloud-function/transform/adobeanalytics/schema
proj=se-korea-sandbox
scm_dir=/root/cloud-function/transform/adobeanalytics/schema

tbl=01-lgesaen
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/${tbl}.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=browser
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=browser-type
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=color-depth
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=connection-type
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=country
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=event
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=javascript-version
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=languages
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=operating-systems
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=plugins
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=referrer-type
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=resolution
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}

tbl=search-engines
echo $tbl
bq mk --table \
--project_id=${proj} \
--location=asia-northeast3 \
--schema=${scm_dir}/kv.json \
--time_partitioning_type=HOUR \
0120_dev_lge_rd_adobeanalytics.${tbl}
