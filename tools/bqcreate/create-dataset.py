# Copyright 2019 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import os
import logging
import sys, getopt
import csv
import logging
import time

from google.cloud import bigquery

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')


def create_dataset(dataset_id: str):

    # [START bigquery_create_dataset]

    # Construct a BigQuery client object.
    client = bigquery.Client()

    # TODO(developer): Set dataset_id to the ID of the dataset to create.
    # dataset_id = "{}.your_dataset".format(client.project)

    # Construct a full Dataset object to send to the API.
    dataset = bigquery.Dataset(dataset_id)

    # TODO(developer): Specify the geographic location where the dataset should reside.
    # dataset.location = "europe-west1"
    this_gcp_region = os.environ.get('GCP_REGION')
    dataset.location = os.environ.get('GCP_REGION')

    # Send the dataset to the API for creation, with an explicit timeout.
    # Raises google.api_core.exceptions.Conflict if the Dataset already
    # exists within the project.
    
    print(f'DATASET={dataset_id} GCP_REGION={this_gcp_region}')
    time.sleep(2)
    
    dataset = client.create_dataset(dataset, timeout=30)  # Make an API request.
    
    print("Created dataset {}.{}".format(client.project, dataset.dataset_id))
    # [END bigquery_create_dataset]



def main(argv):
        
    # csv file 
    # project_id,dataset_id
    
    # -i INPUTFILE
    
    input_file='input.csv'
    
    try:
        opts, args = getopt.getopt(argv,"i:")
    except getopt.GetoptError:
        print('create-dataset.py -i INPUT_FILE')
        
        sys.exit(2)
        
    for opt, arg in opts:
      if opt in ("-i"):
         input_file = arg

    logging.info(f'INPUT_FILE={input_file}' )
    time.sleep(2) 
        
    with open(input_file) as csv_file:
        csv_reader = csv.reader(csv_file, delimiter=',')
        line_count = 0
        for row in csv_reader:
            if proj1.startswith('#'):
                continue
            
            proj1 = row[0]
            ds1 = row[1]
            line_count += 1
            print(f'INPUT {proj1} {ds1}')
            create_dataset( proj1+'.'+ds1 )
    

    print(f'Processed {line_count} lines.')

    
if __name__=="__main__":
    
    main(sys.argv[1:])


logging.info(f'END: {__file__}')
