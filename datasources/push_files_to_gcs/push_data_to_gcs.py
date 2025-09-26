from doctest import OutputChecker
from google.cloud import storage

import time
import os
import shutil
from dotenv import load_dotenv
import logging
import json
import sys, getopt

from os import path
from datetime import datetime, timedelta

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

# for simulation, DO NOT execute
is_simulate=0

script_dir = os.path.dirname(os.path.realpath(__file__))

base_proj_dir = script_dir + '../../'
base_output_dir = base_proj_dir + '/output'

config_dir = script_dir + '/config'

logging.info(f'SCRIPT_DIR={script_dir}')
logging.info(f'CONFIG_DIR={config_dir}')

load_dotenv()

try:
    opts, args = getopt.getopt(sys.argv[1:],"sc:")
except getopt.GetoptError:
    print('push_data_to_gcs.py -c config_file')
    print('     config_file is OPTIONAL, if none, then default file')
    
    sys.exit(2)

for opt, arg in opts:
    if opt in ("-s"):
        is_simulate=1
        logging.info("ONLY SIMULATING - NO CHANGES WILL HAPPEN")
    if opt in ("-c"):
        config_file = arg

time.sleep(3)
config_file = config_dir+'/push_data_to_gcs.json'

for opt, arg in opts:
    if opt in ("-c"):
        config_file = arg

logging.info(config_file)


f_config = open(config_file, 'r')
config_json = json.loads(f_config.read())

properties = config_json['properties']

ETL_02_TRANSFORM_BUCKET_NAME=''
if 'ETL_02_TRANSFORM_BUCKET_NAME' in properties:
    ETL_02_TRANSFORM_BUCKET_NAME = properties['ETL_02_TRANSFORM_BUCKET_NAME']
    
ETL_03_LOAD_BUCKET_NAME = properties['ETL_03_LOAD_BUCKET_NAME']
ETL_00_ARCHIVE_BUCKET_NAME = properties['ETL_00_ARCHIVE_BUCKET_NAME']

GCS_01_RAW_DATA_FOLDER=properties['GCS_01_RAW_DATA_FOLDER']
GCS_02_TRANSFORMED_DATA_FOLDER=properties['GCS_02_TRANSFORMED_DATA_FOLDER']


LOC_01_RAW_DATA_FOLDER = properties['LOC_01_RAW_DATA_FOLDER']
LOC_02_TRANSFORMED_DATA_FOLDER = properties['LOC_02_TRANSFORMED_DATA_FOLDER']

LOC_GCS_PUSHED_FOLDER= properties['LOC_GCS_PUSHED_FOLDER']

LOC_04_ARCHIVE_E_FOLDER = properties['LOC_04_ARCHIVE_E_FOLDER']
LOC_04_ARCHIVE_TR_FOLDER = properties['LOC_04_ARCHIVE_TR_FOLDER']


ETL_TRANSFORM=2
ETL_LOAD=3

#
# Check local output/ folders and move to common output folder
#     mv datasources/DATASOURCENAME/output/*.json output/
#
def check_and_process(x_source):

    # SOURCE: each datasource output folder
    #   FROM:  datasources/sprinkr/output/*.json
    #   TO:    output/*
    
    logging.info(f'BEGIN: check_and_process: )
    
    # if absolute path, use absolute path
    # adobe ftp is - absolute path
    if LOC_01_RAW_DATA_FOLDER.startswith('/'):
        local_ds_output_folder = LOC_01_RAW_DATA_FOLDER
        local_ds_transform_folder = LOC_01_RAW_DATA_FOLDER            
    else:
        local_ds_output_folder = script_dir + '/../' + x_source + '/output'
        local_ds_transform_folder = script_dir + '/../' + x_source + '/output/transform'
    
    dir1_list = os.listdir(local_ds_output_folder)
    print(dir1_list)
    
    dir2_list = os.listdir(local_ds_transform_folder)
    print(dir2_list)
    
    now_dt = datetime.now()
    # wait until Tranform file is at least 5 minutes old - just to make sure file is done
    compare_dt = datetime.now() - timedelta(minutes=10)

    file_count = 0
    for t_file in dir2_list:
        full_t_file = local_ds_transform_folder + '/' + t_file
        tf_time = datetime.fromtimestamp(path.getctime(full_t_file))
        
        # print(f'TRANSFORM_FILE: {full_t_file}')

        # if the transform file is at least 10 minutes old
        if tf_time < compare_dt:
            file_count = file_count + 1
            print('transform is is older than 10 minutes - process it')
            
            # 1) LOCAL 1-extracted   data move to "output/"
            # 2) LOCAL 2-transformed data move to "output/transform/"
            raw_file = local_ds_output_folder + '/' + t_file
            transform_file = local_ds_transform_folder + '/' + t_file
            
            if is_simulate:
                logging.info(f'SIMULATION ONLY')
            else:
                # 1 - move raw files     
                shutil.move(raw_file, LOC_01_RAW_DATA_FOLDER)
                # 2 - move transformed files
                shutil.move(transform_file, LOC_02_TRANSFORMED_DATA_FOLDER)

        else:
            print('tf is still fresh')
    
    print(f'TRANSFORM FILE COUNT={file_count}')
    # check that the transform file is at least 5 minutes old (avoid in-flight files)
        
    logging.info("END: check_and_process")

##############################################
# Push a single file to Google Cloud Storage
###############################################    
def push_file_to_gcs(bucket_name, bucket_folder, local_folder, file_name):
    
    logging.info(f'begin function: push_file_to_gcs')

    full_local_file=local_folder+file_name
    
    logging.info(f'PUSH to {bucket_name}')
    
    storage_client  = storage.Client()
    bucket = storage_client.get_bucket(bucket_name)

    full_gcs_file=bucket_folder+file_name
    
    file_size = os.path.getsize(full_local_file)
    if file_size < 10:
        logging.info(f'Too Small or Zero {file_size}: {full_local_file}' )
        logging.info(f'end function: push_file_to_gcs')
        return
    
    is_a_dir = os.path.isdir(full_local_file)
    
    if not is_a_dir:
        logging.info(f'COPY: {full_local_file} -- {full_gcs_file}' )
    
    if is_simulate:
        logging.info(f'SIMULATION ONLY')
    else:
        # gcs target
        # source - local
        blob = bucket.blob(full_gcs_file)
        if is_a_dir:
            logging.info(f'IS a Directory: {full_local_file}')
        else:
            blob.upload_from_filename(full_local_file)
        
    logging.info(f'end function: push_file_to_gcs')
    

##############################################
# Check if a single file exist in Google Cloud Storage
###############################################    
def check_if_file_in_gcs(bucket_name, bucket_folder, file_name):
    
    logging.info(f'begin function: check_if_file_in_gcs')
    
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    logging.info(f'end function: check_if_file_in_gcs')
    
    return storage.Blob(bucket=bucket, name=bucket_folder+file_name).exists(storage_client)


##############################################
# GCS - for load to BQ - Cloud Function trigger will run
##############################################
def push_and_check_files_for_etl( etl_type, gcs_folder, local_folder, destination_folder):
 
    x_bucket=''
    
    if etl_type == ETL_TRANSFORM:
        x_bucket=ETL_02_TRANSFORM_BUCKET_NAME
    if etl_type == ETL_LOAD:
        x_bucket=ETL_03_LOAD_BUCKET_NAME        
    
    files = os.listdir(local_folder)
    
    # 1 - Get files from a local folder and push them to Google Cloud Storage
    f_count=0
    for file_name in files:
        f_count = f_count + 1
        if f_count % 50 == 0:
            time.sleep(1)
                    
        # api source files - always starts with data source "prefix"
        #     bing, brightcove, sprinklr, etc 
        datasource_prefix = file_name.split('_')[0]
        # full_gcs_folder = gcs_folder + '/' +datasource_prefix + '/'
        full_gcs_folder = ''
        
        push_file_to_gcs(ETL_03_LOAD_BUCKET_NAME, full_gcs_folder, local_folder, file_name)

    # 2 - Check if files is on Google Cloud Storage and move them to local destination folder
    f_count=0    
    for file_name in files:
        f_count = f_count + 1
        if f_count % 50 == 0:
            time.sleep(1)
            
        if(check_if_file_in_gcs(ETL_03_LOAD_BUCKET_NAME, gcs_folder, file_name)):
            if is_simulate:
                logging.info(f'SIMULATION ONLY')
            else:        
                shutil.move(local_folder+file_name, destination_folder+file_name)

##############################################
# GCS - archive
##############################################
def push_and_check_files_for_archive( gcs_folder, local_folder, destination_folder):
 
    files = os.listdir(local_folder)
    
    # 1 - Get files from a local folder and push them to Google Cloud Storage
    for file_name in files:
        push_file_to_gcs(ETL_00_ARCHIVE_BUCKET_NAME, gcs_folder, local_folder, file_name)

    # 2 - Check if files is on Google Cloud Storage and move them to local destination folder
    for file_name in files:
        if(check_if_file_in_gcs(ETL_00_ARCHIVE_BUCKET_NAME, gcs_folder, file_name)):
            if is_simulate:
                logging.info(f'SIMULATION ONLY')
            else:        
                shutil.move(local_folder+file_name, destination_folder+file_name)


def main():
    
    # 1 - Extract - each API data extract to "datasources/DATASOURCE/output" folder
    # 2 - Transform - data transform to      "datasources/DATASOURCE/output/transform" folder
    #       if there is a file in "transform" folder, that means it's ready to be process
    
    # LOCAL to GCS: copy BOTH local 1 and 2 file to GCS
    # GCS: onfirm GCS, the file was written successfully
    # LOCAL: save the 1 and 2 file locally, move to "archive" folder localy
    

    logging.info("BEGIN: check_and_process")
    
    datasources = config_json['datasources']
    
    for x_source in datasources:
        
        is_adobe = True if x_source == 'adobe' else False
        
        source_param = datasources[x_source]
        
        time.sleep(3)
        
        print(x_source)
        
        check_and_process(x_source)
        
        time.sleep(3)
        
        ## 20220725 - aaron.ko testing, remove this line once ready
        # return

        # LOC_01_RAW_DATA_FOLDER
        files = os.listdir(LOC_01_RAW_DATA_FOLDER)
        for file_name in files:
            full_file = LOC_01_RAW_DATA_FOLDER + '/' + file_name
            os.rename(full_file, full_file.replace(' ', '__'))

        # LOC_02_TRANSFORMED_DATA_FOLDER
        files = os.listdir(LOC_02_TRANSFORMED_DATA_FOLDER)
        for file_name in files:
            full_file = LOC_02_TRANSFORMED_DATA_FOLDER + '/' + file_name
            os.rename(full_file, full_file.replace(' ', '__'))
            
        # 1 - Get files from a local folder and push them to Google Cloud Storage    
        
        # 01 Extractd data is ready to be moved to "ARCHIVE" bucket    
        push_and_check_files_for_archive(
                            GCS_01_RAW_DATA_FOLDER, 
                            LOC_01_RAW_DATA_FOLDER, 
                            LOC_04_ARCHIVE_E_FOLDER)
        

        # 02 Transformed data is ready to be moved to "LOAD" bucket
        
        push_and_check_files_for_etl(
                            ETL_LOAD,
                            GCS_02_TRANSFORMED_DATA_FOLDER, 
                            LOC_02_TRANSFORMED_DATA_FOLDER,
                            LOC_GCS_PUSHED_FOLDER)
        
        # 02 Transformed data is ready to be moved to "ARCHIVE" bucket
        #    adobe data does not do transform,  send to GCS for transform phase
        if not is_adobe:
            push_and_check_files_for_archive(
                                GCS_02_TRANSFORMED_DATA_FOLDER, 
                                LOC_02_TRANSFORMED_DATA_FOLDER, 
                                LOC_04_ARCHIVE_TR_FOLDER)
    

if __name__ == "__main__":
    main()

logging.info(f'END: {__file__}')

