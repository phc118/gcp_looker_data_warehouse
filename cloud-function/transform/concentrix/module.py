# External dependencies
import ast, json, os
import pandas as pd
from google.cloud import storage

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

        blob.upload_from_string(contents, content_type="text/csv" if destination_blob_name.find(".csv") > -1 else "application/json")
        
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
        print(topic_path)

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

        return ast.literal_eval(bytes.decode("utf-8"))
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
        self._dataframe[key].replace(to_replace=regex, value="", regex=True, inplace=True)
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