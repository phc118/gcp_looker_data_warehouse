"""
BaseTranform - parent class for all Transform classes 
"""
import json, os
import pandas as pd
from datetime import datetime

from sharedmodules.resource import Resource
from sharedmodules.enum import PREFIX
from sharedmodules.gcp_gcs_manager import GCPStorage
from sharedmodules.gcp_bq_manager import BigQuery
from sharedmodules.utils import byte_to_string
# T of ETL, Step 2

class BaseTransform(Resource):
    """Base class for Transform Classes."""

    def __init__(self, file_name):
        
        self._file_name = file_name

        self._extract_bucket_name = PREFIX.EXTRACT_BUCKET_NAME
        self._transform_bucket_name = PREFIX.TRANSFORM_BUCKET_NAME
       

    def download_blob_as_string(self):
        self._gcpstorage = GCPStorage()
        self._download_blob_as_string = self._gcpstorage.download_blob_as_string(self._extract_bucket_name, self._file_name)        

    def transform(self):
        upload_data = ''
    
    def string_to_json(self, jsonstr):
        return json.loads(jsonstr)

    def remove_nan_data(self, row):
        return row.dropna().to_json(orient='columns') + "\n"

    def dataframe_to_json(self, dataFrame):
        upload_string = ""
        for idx, row in dataFrame.iterrows():
            upload_string += self.remove_nan_data(row)
        return upload_string
    
    def change_dataframe_column_all_value(self, dataframe, key, data):
        self._dataframe[key] = data
        
    def remove_specialchar_from_column_name(self, dataframe):
        self._dataframe.columns = dataframe.columns.str.replace(r'[^0-9a-zA-Z-]', '', regex=True)

    def replace_dataframe_value_regex(self, dataframe, key, regex):
        self._dataframe[key].replace(to_replace=regex, value="", regex=True, inplace=True)

    def add_file_name(self):
        self._dataframe["file_source"] = self._file_name.split('_')[0]
        self._dataframe["file_country"] = self._file_name.split('_')[1]
        self._dataframe["file_account"] = self._file_name.split('_')[2]
        self._dataframe["file_category"] = self._file_name.split('_')[3]
        self._dataframe["file_load_timestamp"] = str(pd.to_datetime('today'))
        self._dataframe["file_update"] = self._file_name.split('_')[4].split('.')[0]

    def exception_handler(self, program:str, error_data:object):
        self._bigquery = BigQuery(project_id=os.environ['GCP_PROJECT_ID'])
        self._bigquery.error_reporting("TRANSFORM", program, self._file_name, error_data)
    
    def dir_to_errorobj(self, error:int):
            
        datasource_dir = os.path.dirname(os.path.realpath(__file__))
    
        source_file = open(datasource_dir + "/error.json")
        sources = json.load(source_file)

        return sources.get(str(error))

# END OF BaseTransform