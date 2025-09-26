# External dependencies
import ast, json
import pandas as pd
from google.cloud import storage
import gzip
import tarfile

# Internal dependencies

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

        blob.upload_from_string(contents, content_type="text/csv" if destination_blob_name.find("csv") > -1 else "application/json")
    # [END storage_file_upload_from_memory]

    # [START upload_blob_from_memory_tsv]
    def upload_blob_from_memory_tsv(self, bucket_name, contents, destination_blob_name):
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

        blob.upload_from_string(contents, content_type="text/tab-separated-values", timeout=180)
    # [END upload_blob_from_memory_tsv]

    # [START upload_blob_from_filename_tsv]
    def upload_blob_from_filename_tsv(self, bucket_name, filename, destination_blob_name):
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

        blob.upload_from_filename(filename, content_type="text/tab-separated-values", timeout=180)
    # [END upload_blob_from_filename_tsv]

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

    # [START download_blob]
    def download_blob(self, bucket_name, source_blob_name, file_name_local):
        """Downloads a blob from the bucket, and store a file."""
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
        content = blob.download_as_string()

        with open(file_name_local, mode='wb') as f:
            f.write(content)
    # [END download_blob]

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
        self._dataframe.columns = self._dataframe.columns.str.replace(r'[^0-9a-zA-Z]', '', regex=True)
    # [END remove_specialchar_from_column_name]

    # [START replace_dataframe_value_regex]
    def replace_dataframe_value_regex(self, key, regex):
        self._dataframe[key].replace(to_replace=regex, value="", regex=True, inplace=True)
    # [END replace_dataframe_value_regex]

    # [START replace_dataframe_value_regex]
    def add_file_name(self, keys):
        for key in keys:
            if key == "source": self._dataframe[key] = self._file_name.split('/')[0]
            elif key == "country": self._dataframe[key] = self._file_name.split('_')[1]
            elif key == "account": self._dataframe[key] = self._file_name.split('_')[2]
            elif key == "category": self._dataframe[key] = self._file_name.split('_')[3]
            elif key == "loadtimestamp": self._dataframe[key] = str(pd.to_datetime('today'))
            elif key == "date": self._dataframe[key] = self._file_name.split('_')[4].split('.')[0]
    # [END replace_dataframe_value_regex]

    # [START decompress_gz_as_string]
    def decompress_gz_as_string(self):
        """ Decompress a GZ file, containing a single file, and retrun its content as string """
        # with gzip.open(self._file_name, 'rt') as gz:
        with gzip.open(self._file_name, 'r') as gz:
            file_content = gz.read()
        return file_content
    # [END decompress_gz_as_string]

    # [START decompress_gz_as_string_list]
    def decompress_gz_as_string_list(self, max_line):
        """ Decompress a GZ file, containing a single file, and retrun its content as string list """
        file_content = self.decompress_gz_as_string()

        i = 0
        content_sub = b""
        file_content_list = list()
        for line in file_content.splitlines(True):
            if i / 5000 == 1:
                print("i, List Size: {}, {}".format(str(i), str(len(file_content_list))))
            if i > max_line:
                file_content_list.append(content_sub)
                content_sub = b""
                i = 0
            content_sub += line
            i += 1
        file_content_list.append(content_sub)
        return file_content_list
    # [END decompress_gz_as_string_list]

    # [START split_as_string]
    def split_as_string(self, max_line):
        """ Decompress a GZ file, containing a single file, and retrun its content as string list """

        file_content_list = list()
        dfs = [self._dataframe.loc[i:i+max_line-1, :] for i in range(0, len(self._dataframe), max_line)]
        for i, df_i in enumerate(dfs):
            file_content_list.append(df_i.to_csv(index=False, header=False, sep='\t', encoding='ISO-8859-1'))

        return file_content_list
    # [END split_as_string]

    # [START remove_rows_from_string]
    def remove_rows_from_string(self, str, row_number):
        """ Remove line(s) of string from the top with row_number starting with 0 """
        removed_list = str.splitlines(True)[row_number:]
        return "".join(removed_list)
    # [END remove_rows_from_string]
