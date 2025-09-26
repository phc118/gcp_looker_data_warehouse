from google.cloud import bigquery
from google.oauth2 import service_account

import json
import os
import logging
import sys, getopt

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')
      

def process_ds(x_proj_id):

    #gcpclient = bigquery.Client(project=x_proj_id)

    key_path = "pj-lge-c-dashboard-b60b9b49f6e2.json"
    credentials = service_account.Credentials.from_service_account_file(key_path, scopes=["https://www.googleapis.com/auth/cloud-platform"])
    gcpclient = bigquery.Client(credentials=credentials, project=credentials.project_id)
    datasets = list(gcpclient.list_datasets())  # Make an API request.
    project = gcpclient.project

    if datasets:
        print("Datasets in project {}:".format(project))
        for dataset in datasets:
            ds_id = dataset.dataset_id
            if(ds_id == "0121_prod_lge_rd_sprinklr"):
                tables = gcpclient.list_tables(ds_id)  # Make an API request.

                # print("Tables contained in '{}':".format(ds_id))
                tcount = 0
                for table in tables:
                    rcount = 0
                    
                    #delete rows before September 1st
                    query = """SELECT * FROM `""" + "{}.{}.{}".format(table.project, table.dataset_id, table.table_id) + """`""" # """` WHERE file_load_timestamp < '2022-09-01 00:00:00'"""
                    query_job = gcpclient.query(query)
                    #print(query_job.result())
                    tcount = tcount+1
                    for row in query_job:
                        rcount = rcount+1
                    
                    rcountstr = str(rcount)
                    print("{}.{}.{} {}rows".format(table.project, table.dataset_id, table.table_id, rcountstr))
                tcountstr = str(tcount)

                print(f'{x_proj_id},{ds_id},{tcountstr} Tables')

    else:
        print("{} project does not contain any datasets.".format(project))



def main(argv):

         
	
	#project_id = os.environ.get('GCP_PROJECT_ID')
	project_id = "pj-lge-c-dashboard"
	process_ds(project_id)


if __name__=="__main__":
    
    main(sys.argv[1:])


logging.info(f'END: {__file__}')

