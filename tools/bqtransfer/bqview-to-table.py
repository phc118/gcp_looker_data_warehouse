import google.protobuf.json_format
from google.protobuf.timestamp_pb2 import Timestamp
from google.cloud import bigquery_datatransfer
from google.cloud import bigquery_datatransfer_v1

import json
import os
import logging
import sys, getopt

import glob
from google.cloud import bigquery
from google.oauth2 import service_account

import re

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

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
    

    # edl_key='edl-svc-account-key.json'

    src_project=SRC_PROJECT_ID
    src_ds=SRC_DATASET_ID
    src_table = ''

    dest_project=DEST_PROJECT_ID
    dest_ds=DEST_DATASET_ID
    dest_table = ''

    # key_path = glob.glob(edl_key)[0]
    # Credentials 객체 생성
    # credentials = service_account.Credentials.from_service_account_file(key_path)
    # GCP 클라이언트 객체 생성
    
    
    ## (1) - SOURCE - list the tables.  project = SOURCE PROJECT
    # client = bigquery.Client(credentials = credentials, project = credentials.project_id)
    # client = bigquery.Client(credentials = credentials, project = src_project)
    client = bigquery.Client(project = src_project)
    
    tables = client.list_tables(src_ds) # Make an API request.
    #print("Tables contained in '{}':".format(dataset_id))


    ## (2) - DEST  project = DESTINATION PROJECT
    # client = our GCP
    # client = bigquery.Client(credentials = credentials, project = dest_project)
    client = bigquery.Client(project = dest_project)

    for table in tables:
        src_table = table.table_id
        dest_table = re.sub('^V_','T_',src_table)

        print("{}.{}.{} -- {}".format(table.project, table.dataset_id, table.table_id, dest_table))

        ## target_table = 'pj-lge-c-dashboard-dev.OB_00059.V_L0LGCO_MKT_SPEC_M'

        source_full = src_project+'.'+src_ds+'.'+src_table;
        target_full = dest_project+'.'+dest_ds+'.'+dest_table

        # query = """select * from `pj-lge-edl.OB_00059.V_L0LGCO_MKT_SPEC_M`"""
        query =  """select * from `""" + source_full + "`"""

        print(f'SOURCE                {source_full}')
        print(f'DESTINATION output to {target_full}')
        print(query)

        # x_job_config = bigquery.QueryJobConfig(destination=target_full)
        # query_job = client.query(query, job_config=x_job_config)

    if False:
        query_job = []

        print("query data")
        print(query_job)

        i=1
        for row in query_job:
            print(i)
            i=i+1
        


def main(argv):

    try:
        opts, args = getopt.getopt(argv,"c:")
    except getopt.GetoptError:
        print('bqview-to-table.py -c config_file')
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

