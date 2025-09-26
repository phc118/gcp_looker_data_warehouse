from google.cloud import storage
from datetime import datetime


class GCPStorage(Exception):
    def __init__(self):
        self.msg = "storage error"

    #upload string to gcs
    def gcs_upload_from_string(BUCKET_NAME:str, FILE_PATH:str, DATA:str):
        clients = storage.Client()
        bucket = clients.get_bucket(BUCKET_NAME)
        blob = bucket.blob(FILE_PATH)
        blob.upload_from_string(DATA, content_type='application/json')

    # [START storage_list_files]
    def list_blobs(bucket_name):
        """Lists all the blobs in the bucket."""
        # bucket_name = "your-bucket-name"

        storage_client = storage.Client()

        # Note: Client.list_blobs requires at least package version 1.17.0.
        blobs = storage_client.list_blobs(bucket_name)

        return blobs
    # [END storage_list_files]

     # [START exist_check_blob]
    def exist_check_blob(bucket_name, destination_blob_name):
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
    def upload_blob_from_memory(bucket_name, contents, destination_blob_name):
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

        blob.upload_from_string(contents)
    # [END storage_file_upload_from_memory]


    # [START storage_download_file]
    def download_blob_as_string(self, bucket_name, source_blob_name):
        """Downloads a blob from the bucket."""
        # The ID of your GCS bucket
        # bucket_name = "your-bucket-name"

        # The ID of your GCS object
        # source_blob_name = "storage-object-name"

        storage_client = storage.Client()

        bucket = storage_client.bucket(bucket_name)

        # Construct a client side representation of a blob.
        # Note `Bucket.blob` differs from `Bucket.get_blob` as it doesn't retrieve
        # any content from Google Cloud Storage. As we don't need additional data,
        # using `Bucket.blob` is preferred here.
        blob = bucket.blob(source_blob_name)
        return blob.download_as_string()


    # [END storage_download_file]

    def getToday():
        return datetime.strftime(datetime.now(), '%Y%m%d')

    class GCSAccess(Exception):
        def __init__(self):
            self.msg = "auth error"



