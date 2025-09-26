# bqtransfer-dataset.py -c config_file
#  config_file is OPTIONAL, if none, then it will use the default config file

from re import T

import google.protobuf.json_format
from google.protobuf.timestamp_pb2 import Timestamp
from google.cloud import bigquery_datatransfer
from google.cloud import bigquery_datatransfer_v1

import json
import os
import logging
import sys, getopt

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

transfer_client = bigquery_datatransfer.DataTransferServiceClient()

script_dir = os.path.dirname(os.path.realpath(__file__))

# if you have separate config dire
config_dir = script_dir + "/../config/"
# if you script and script-config.json are in same folder
config_dir = script_dir + '/'

gcp_env = os.environ['GCP_ENV']

logging.info("before config json print")


###############################################
# begin main section
###############################################

def process_one_transfer( transfer_obj ):
    x = 1
    
    src_obj = transfer_obj['source']
    dest_obj = transfer_obj['destination']
    
    DEST_PROJECT_ID = dest_obj['dest_project_id'].replace('{GCP_ENV}',gcp_env)
    DEST_DATASET_ID = dest_obj['dest_dataset_id'].replace('{GCP_ENV}',gcp_env)

    SRC_PROJECT_ID = src_obj['source_project_id'].replace('{GCP_ENV}',gcp_env)
    SRC_DATASET_ID = src_obj['source_dataset_id'].replace('{GCP_ENV}',gcp_env)
    
    logging.info(f'DEST_PROJECT_ID = {DEST_PROJECT_ID}')
    logging.info(f'DEST_DATASET_ID = {DEST_DATASET_ID}')
    
    logging.info(f'SRC_PROJECT_ID = {SRC_PROJECT_ID}')
    logging.info(f'SRC_DATASET_ID = {SRC_DATASET_ID}')

    
    sched_option = transfer_obj['schedule_options']
    transfer_name = transfer_obj['name']
    
    print(f'transfer_name={transfer_name}')
    # return

    transfer_config = {
        "destination_dataset_id": DEST_DATASET_ID,
        "display_name": transfer_name,
        "data_source_id": "cross_region_copy",
        "params": {
            "source_dataset_id": SRC_DATASET_ID,
            "source_project_id": SRC_PROJECT_ID,
            "overwrite_destination_table": True,
        },
        "schedule": sched_option
    }
    transfer_config = google.protobuf.json_format.ParseDict(
        transfer_config,
        bigquery_datatransfer_v1.types.TransferConfig()._pb,
    )
     
    transfer_config = transfer_client.create_transfer_config(
        parent=transfer_client.common_project_path(DEST_PROJECT_ID),
        transfer_config=transfer_config,
    )
    logging.info(f'Created transfer config: {transfer_config.name}')  



def main(argv):

    try:
        opts, args = getopt.getopt(argv,"c:")
    except getopt.GetoptError:
        print('bqtransfer-dataset.py -c config_file')
        print('     config_file is OPTIONAL, if none, then default file')
        
        sys.exit(2)
    
    config_file = config_dir+'/bqtransfer-dataset-config.json'
    
    for opt, arg in opts:
      if opt in ("-c"):
         config_file = arg

    logging.info(config_file)

    config = open(config_file, 'r')
    config_json  = json.load(config)
    
    
    for item in config_json:
        print("item")
        print(item)
        transfer_obj = config_json[item]
        process_one_transfer( transfer_obj )


if __name__ == "__main__":
    main(sys.argv[1:])

logging.info(f'END: {__file__}')

# END
