'''main module for Cloud Function'''
import time, os, json
import pandas as pd
import logging

# Internal dependencies
from variables import Constants
from module import exist_check_blob, upload_blob_from_gcs_json, upload_blob_from_gcs_csv, upload_blob_from_gcs_tsv, table_exists, download_blob_as_string, make_schema, create_table, pub_sub_publish

KEY_FILE_LOCATION = r""


def upload_blob_from_gcs(prject_id, dataset_id, table_id, gcs_full_path):
    
    try:
        if gcs_full_path.find(Constants.JSON_FILE.value) > -1:
            upload_blob_from_gcs_json(prject_id, dataset_id, table_id, gcs_full_path)

        elif gcs_full_path.find(Constants.CSV_FILE.value) > -1:
            upload_blob_from_gcs_csv(prject_id, dataset_id, table_id, gcs_full_path)

        elif gcs_full_path.find(Constants.TSV_FILE.value) > -1:
            upload_blob_from_gcs_tsv(prject_id, dataset_id, table_id, gcs_full_path)

    except Exception as e_obj:
        if e_obj.errors[0]['reason'].find("rateLimitExceeded") > -1:
            time.sleep(8)
            logging.warning("Run the upload again.")
            upload_blob_from_gcs(prject_id, dataset_id, table_id, gcs_full_path)
        else:
            if gcs_full_path.find(Constants.CSV_FILE.value) > -1: file_format = "CSV"
            if gcs_full_path.find(Constants.JSON_FILE.value) > -1: file_format = "JSON"

def main(event, context):
    logging.info("BEGIN: main()")
    
    try:
        extract_bucket_name = event['bucket']
        file_name = event['name']

        logging.info(file_name)
        # Get Datasource information using source.json
        datasource = file_name.split('_')[0]

        script_dir = os.path.dirname(os.path.realpath(__file__))
        source_file = open(script_dir + '/source.json')
        sources = json.load(source_file)
        
        # Get information
        projectId = "se-korea-sandbox"
        topic = "lge-etl-monitoring-prod"
        datasetId = ''
        for source in sources.get('datasource'):
            if source.get('name') == datasource:
                datasetId = source.get('bigquery').get('datasetId')

        if datasetId == '':
            datasource = file_name
            for source in sources.get('datasource'):
                if source.get('name') == datasource:
                    datasetId = source.get('bigquery').get('datasetId')

        tableId = file_name.split("_")[3]

        if exist_check_blob(extract_bucket_name, file_name):
            gcs_file_path = "gs://" + extract_bucket_name + "/" + file_name

            full_table_path = projectId + "." + datasetId + "." + tableId
            

            if not table_exists(full_table_path):
                schema = make_schema(download_blob_as_string(extract_bucket_name, file_name).decode("utf-8"), file_name)
                
                if len(schema) > 0: create_table(full_table_path, schema)
            upload_blob_from_gcs(projectId, datasetId, tableId, gcs_file_path)
                
    except Exception as e_obj:
        logging.error(e_obj)

    logging.info("END: main()")

if __name__ == '__main__':
    event = {
        "bucket" : "mmse-etl-03-load-manual-dev",
        "name" : "nps_global_default_purchase_2022-12-07_004550.csv"
    }
    main(event, None)
