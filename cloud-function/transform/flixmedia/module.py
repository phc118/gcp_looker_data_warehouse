# External dependencies
import re, os, io, ast
import logging
import glob, json
import pandas as pd
from google.cloud import storage
from google.cloud import bigquery
from google.cloud.exceptions import NotFound

# Internal dependencies
from variables import FUNCTION_NAME, TYPE, ETC, PREFIX, BIGQUERY_DATASET

class MainModule:
        # [START storage_list_files]
    def list_blobs(self, bucket_name):
        """Lists all the blobs in the bucket."""
        # bucket_name = "your-bucket-name"

        storage_client = storage.Client()

        # Note: Client.list_blobs requires at least package version 1.17.0.
        blobs = storage_client.list_blobs(bucket_name)

        return blobs
    # [END storage_list_files]

    # [START exist_check_blob]
    def exist_check_blob(self, bucket_name, destination_blob_name):
        """Check if the blob exists in the bucket."""

        # The ID of your GCS bucket
        # bucket_name = "your-bucket-name"

        # The ID of your GCS object
        # destination_blob_name = "storage-object-name"

        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(destination_blob_name)

        return blob.exists()
    # [END exist_check_blob]

    # [START storage_file_upload_from_memory]
    def upload_blob_from_memory(self, bucket_name, contents, destination_blob_name):
        """Uploads a file to the bucket."""

        # The ID of your GCS bucket
        # bucket_name = "your-bucket-name"
        # The contents to upload to the file
        # contents = "these are my contents"

        # The ID of your GCS object
        # destination_blob_name = "storage-object-name"

        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(destination_blob_name)

        blob.upload_from_string(contents, content_type="text/csv" if destination_blob_name.find(ETC.CSV_FILE.value) > -1 else "application/json")
        
    # [END storage_file_upload_from_memory]

    # [START storage_download_file]
    def download_blob_as_string(self, bucket_name, source_blob_name):
        """Downloads a blob from the bucket."""
        # The ID of your GCS bucket
        # bucket_name = "your-bucket-name"

        # The ID of your GCS object
        # source_blob_name = "storage-object-name"

        # The path to which the file should be downloaded
        # destination_file_name = "local/path/to/file"

        storage_client = storage.Client()

        bucket = storage_client.bucket(bucket_name)

        # Construct a client side representation of a blob.
        # Note `Bucket.blob` differs from `Bucket.get_blob` as it doesn't retrieve
        # any content from Google Cloud Storage. As we don't need additional data,
        # using `Bucket.blob` is preferred here.
        blob = bucket.blob(source_blob_name)
        return blob.download_as_string()
    # [END storage_download_file]   

    # [START storage_delete_file]
    def delete_blob(self, bucket_name, blob_name):
        """Deletes a blob from the bucket."""
        # bucket_name = "your-bucket-name"
        # blob_name = "your-object-name"

        storage_client = storage.Client()

        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        blob.delete()
    # [END storage_delete_file]

    # [START pub_sub_publish]
    def pub_sub_publish(self, data):
        from google.cloud import pubsub_v1

        # TODO(developer)
        # project_id = "your-project-id"
        # topic_id = "your-topic-id"

        publisher = pubsub_v1.PublisherClient()
        # The `topic_path` method creates a fully qualified identifier
        # in the form `projects/{project_id}/topics/{topic_id}`
        project_id = os.environ.get('PROJECT_ID')
        topic = os.environ.get('TOPIC')

        
        topic_path = publisher.topic_path(project_id, topic)
        logging.info(topic_path)

        json_data = {
            "data_source": "google_cloud_storage",
            "errorStatus": {
            },
            "params": {
                "file_name": data.get("file_name"),
                "file_format": "CSV",
                "write_disposition": "APPEND"
            },
            "state": data.get("state"),
            "step": "TRANSFORM"
        }
        
        # Data must be a bytestring
        data = str(json_data).encode("utf-8")
        
        # When you publish a message, the client returns a future.
        future = publisher.publish(topic_path, data)
    # [END pub_sub_publish]

class TransformModule:

    def __init__(self, dataframe, file_name):
        self._dataframe = dataframe
        self._file_name = file_name

    # [START byte_to_string]
    def byte_to_string(bytes):
        """Convert byte data to String."""
        # The form is a string, but a byte
        # bytes = b"data ~ ~ ~ data"

        return ast.literal_eval(bytes.decode(ETC.UTF_8.value))
    # [END byte_to_string]    

    # [START string_to_json]
    def string_to_json(jsonstr):
        """Convert byte string to json."""

        # If JSON is of type as a string
        # jsonstr = "{ key : "value" }"

        return json.loads(jsonstr)
    # [END string_to_json]

    # [START remove_nan_data]
    def remove_nan_data(self, row):
        """Convert byte string to json."""

        # If JSON is of type as a string
        # row = Dataframe.series

        return row.dropna().to_json(orient='columns') + "\n"
    # [END remove_nan_data]

    # [START dataframe_to_json]
    def dataframe_to_json(self):
        upload_string = ""
        for idx, row in self._dataframe.iterrows():
            upload_string += self.remove_nan_data(row)
        return upload_string
    # [END dataframe_to_json]

    # [START change_dataframe_column_all_value]
    def change_dataframe_column_all_value(self, key, data):
        self._dataframe[key] = data
    # [END change_dataframe_column_all_value]

    # [START remove_specialchar_from_column_name]
    def remove_specialchar_from_column_name(self):
        self._dataframe.columns = self._dataframe.columns.str.replace(r'[^0-9a-zA-Z_]', '', regex=True)
    # [END remove_specialchar_from_column_name]
    
    # [START replace_dataframe_value_regex]
    def replace_dataframe_value_regex(self, key, regex):
        self._dataframe[key] = self._dataframe[key].replace(regex, value="", regex=True)
    # [END replace_dataframe_value_regex]

    # [START add_file_name]
    def add_file_name(self):
        self._dataframe["file_source"] = self._file_name.split('_')[0]
        self._dataframe["file_country"] = self._file_name.split('_')[1]
        self._dataframe["file_account"] = self._file_name.split('_')[2]
        self._dataframe["file_category"] = self._file_name.split('_')[3]
        self._dataframe["file_load_timestamp"] = str(pd.to_datetime('today'))
        self._dataframe["file_update"] = self._file_name.split('_')[4].split('.')[0]
    # [END add_file_name]


class ErrorModule:
    def __init__(self, file_name:str, dataset_id:str):
        self._file_name = file_name
        self._dataset_id = dataset_id
        # 오류 여부 확인 변수 
        self._checker = True

        # 파일 명에서 언더바 (_) 정상 개수 확인
        self.count_string(self._file_name, "_")

    # 파일 명에 언더바(_) 개수 확인
    def count_string(self, string_format:str, find_str):
        # 세개 이상이면 정상으로 처리
        if string_format.count(find_str) > 3:

            # 기존 빅쿼리 테이블 명과 파일 명이 맞는 지 확인 
            self.table_name_check(self._file_name)
        else:
            # 언더바(_) 개수가 적을 경우 파일 명칭 오류로 처리
            self.error_reporting(1)

    # 파일 명과 기존 테이블명 일치 확인
    def table_name_check(self, file_name:str):
        client = bigquery.Client()

        table_name = self._dataset_id + "." + self._file_name.split("_")[3]
        
        # 기존 빅쿼리 테이블에 현재 파일 명이 매치할 경우 파일 명 정규식 체크
        if self.table_exists(table_name):
            self.file_name_regex()
        else:
            # 언더바(_) 개수가 적을 경우 파일 명칭 오류로 처리
            self.error_reporting(1)

    # 파일 명 정규식 확인
    def file_name_regex(self):
        
        file_format = r"([a-zA-Z])+\_([a-zA-Z])+\_([a-zA-Z])+\_([a-zA-Z-])+\_([\d-]{8,})+(?=\.(csv))|([a-zA-Z])+\_([a-zA-Z])+\_([a-zA-Z])+\_([a-zA-Z-])+\_([\d-]{8,})+\_([a-zA-Z0-9_-])+(?=\.(csv))"

        # 파일 명칭 체크 정규식과 일치하지 않을 경우 오류로 처리
        # 예상 파일 명 : flixmedia_global_default_AR-Desktop-QR-Report-TrafficSummary_20220629.csv"
        # 보조 파일 명(1) : flixmedia_global_default_AR-Desktop-QR-Report-TrafficSummary_2022-06-29_aaaaaa_.csv"

        # 1. 파일 형식이 다를 경우가 있으므로 날짜 형식에 YYYYMMDD와 YYYY-MM-DD 모두 허용
        # 2. 또한 같은 파일 명이 여러번 나눠서 업로드 할 경우를 위해 날짜 뒤에 파일 명을 붙이는 것에 대한 허용
        if not re.match(file_format, self._file_name): 
            self.error_reporting(1)
    
    # 파일 형식을 확인
    def file_format_check(self, string_dataframe:str):
        df = pd.read_csv(io.StringIO(string_dataframe), sep=",", low_memory=False)

        client = bigquery.Client()

        table_name = self._dataset_id + "." + self._file_name.split("_")[3]
        
        try:
            table = client.get_table(table_name) 
            
            # 기존 테이블과 컬럼 수가 많거나 적을 경우 오류로 처리
            # 즉, 컬럼 수가 다를 경우 오류로 처리
            if len(df.columns) < len(table.schema): self.error_reporting(2)
            elif len(df.columns) > len(table.schema): self.error_reporting(3)
            else :
                # 파일 포맷이 테이블의 형식과 다를 경우 오류로 처리
                result = True
                for c in table.schema:
                    data_type = ""
                    if c.name == "file_load_timestamp": data_type = TYPE.TIMESTAMP.value
                    elif c.name == "RetailerID": data_type = TYPE.STRING.value
                    elif c.name == "ProductID": data_type = TYPE.STRING.value
                    elif c.name == "FlixRetailerID": data_type = TYPE.STRING.value
                    elif c.name == "FlixRetailerId": data_type = TYPE.STRING.value
                    elif c.name == "FlixProductID": data_type = TYPE.STRING.value
                    elif c.name == "VideoID": data_type = TYPE.STRING.value
                    elif c.name == "file_update": data_type = TYPE.STRING.value
                    
                    elif df[c.name].dtype == "object": data_type = TYPE.STRING.value
                    elif df[c.name].dtype == "float64": data_type = TYPE.FLOAT.value
                    elif df[c.name].dtype == "int64": data_type = TYPE.INTEGER.value

                    if not data_type == c.field_type: 
                        result = False
                
                if not result: self.error_reporting(4)
                        
        except NotFound:
            print("Table {} is not found.".format(table_name))
       
    def error_reporting(self, error:int):

        self._checker = False
        
        script_dir = os.path.dirname(os.path.realpath(__file__))
        source_file = open(script_dir + ETC.ERROR_JSON_FILE.value)
        sources = json.load(source_file)

        error_data = sources.get(str(error))

        client = bigquery.Client()
        
        function_name = FUNCTION_NAME.TRANSFORM_FLIXMEDIA.value
            
        table_name = BIGQUERY_DATASET.META.value + "." + ETC.ERROR_CHECK_TABLE.value
        
        rows_to_insert = [{
            "datasource" : PREFIX.FLIXMEDIA.value,
            "step" : ETC.TRANSFORM_STEP.value,
            "function_name" : function_name,
            "file_name" : self._file_name, 
            "file_load_timestamp" : str(pd.to_datetime('today')), 
            "file_error" : error_data["error"], 
            "file_error_description" : error_data["description"]
        }]

        errors = client.insert_rows_json(table_name, rows_to_insert)  # Make an API request.

    # [START bigquery_table_exists]
    def table_exists(self, table_id:str) -> None:

        client = bigquery.Client()
        try:
            client.get_table(table_id)  # Make an API request.
            return True

        except NotFound:
            return False
    # [END bigquery_table_exists]