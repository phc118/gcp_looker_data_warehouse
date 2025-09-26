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

	gcpclient = bigquery.Client(project=x_proj_id)

	datasets = list(gcpclient.list_datasets())  # Make an API request.
	project = gcpclient.project

	if datasets:
		print("Datasets in project {}:".format(project))
		for dataset in datasets:
			ds_id = dataset.dataset_id
			
			tables = gcpclient.list_tables(ds_id)  # Make an API request.

			# print("Tables contained in '{}':".format(ds_id))
			tcount = 0
			for table in tables:
				print("{}.{}.{}".format(table.project, table.dataset_id, table.table_id))
				tcount = tcount+1
			
			tcountstr = str(tcount)

			print(f'{x_proj_id},{ds_id},{tcountstr} Tables')

	else:
		print("{} project does not contain any datasets.".format(project))



def main(argv):

         
	project_id = os.environ.get('GCP_PROJECT_ID')
	process_ds(project_id)


if __name__=="__main__":
    
    main(sys.argv[1:])


logging.info(f'END: {__file__}')

