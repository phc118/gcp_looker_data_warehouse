'''helper module for Load Cloud Function'''
import ast, json, io, os
import pandas as pd
from google.cloud import storage
from google.cloud import bigquery
from google.cloud.bigquery.job import LoadJob
from google.cloud.bigquery.table import Table
from google.cloud.bigquery.retry import DEFAULT_RETRY
from google.cloud.exceptions import NotFound

import logging

# Internal dependencies
from variables import Constants

# [START upload_blob_from_gcs_json]
def upload_blob_from_gcs_json(project_id:str, dataset_id:str, table_id:str, file_path:str):
    """Upload JSON data from Cloud storage to BigQuery"""
    client  = bigquery.Client(project = project_id)
    dataset  = client.dataset(dataset_id)
    table = dataset.table(table_id)

    table_result: Table = client.get_table(table)

    job_config = bigquery.LoadJobConfig()
    job_config.source_format = bigquery.SourceFormat.NEWLINE_DELIMITED_JSON
    job_config.ignore_unknown_values = True
    job_config.schema = table_result.schema
    job: LoadJob = client.load_table_from_uri(file_path, table, job_config=job_config, retry=DEFAULT_RETRY)
    job.result()

    topic = os.environ.get('TOPIC')
    pub_sub_publish({
        "dataset_id" : dataset_id,
        "table_id" : table_id,
        "file_formant" : "JSON",
        "state" : "SUCCEEDED"
    })

    delete_blob(file_path.replace("gs://","").split("/")[0], file_path.replace("gs://","").split("/")[1])
# [END upload_blob_from_gcs_json]

# [START upload_blob_from_gcs_csv]
def upload_blob_from_gcs_csv(project_id:str, dataset_id:str, table_id:str, file_path):
    """Upload CSV data from Cloud storage to BigQuery"""

    client  = bigquery.Client(project = project_id)
    dataset  = client.dataset(dataset_id)
    table = dataset.table(table_id)

    table_result: Table = client.get_table(table)

    job_config = bigquery.LoadJobConfig()
    job_config.source_format = bigquery.SourceFormat.CSV
    job_config.skip_leading_rows = 1
    job_config.ignore_unknown_values = True
    job_config.schema = table_result.schema
    job: LoadJob = client.load_table_from_uri(file_path, table, job_config=job_config)
    job.result()

    topic = "lge-etl-monitoring-prod"
    pub_sub_publish(project_id, topic, {
        "dataset_id" : dataset_id,
        "table_id" : table_id,
        "file_formant" : "CSV",
        "state" : "SUCCEEDED"
    })
    delete_blob(file_path.replace("gs://","").split("/")[0], file_path.replace("gs://","").split("/")[1])
# [END upload_blob_from_gcs_csv]

# [START upload_blob_from_gcs_tsv]
def upload_blob_from_gcs_tsv(project_id:str, dataset_id:str, table_id:str, file_path):
    """Upload CSV data from Cloud storage to BigQuery"""

    client = bigquery.Client(project = project_id)
    dataset = client.dataset(dataset_id)
    table = dataset.table(table_id)
    logging.info("Project: {}, Dataset: {}, Table: {}".format(project_id, dataset_id, table_id))

    table_result: Table = client.get_table(table)

    job_config = bigquery.LoadJobConfig()
    job_config.source_format = bigquery.SourceFormat.CSV
    job_config.field_delimiter = "\t"
    job_config.skip_leading_rows = 0
    job_config.ignore_unknown_values = True
    job_config.write_disposition = "WRITE_APPEND"
    job_config.allow_quoted_newlines = True
    job_config.schema = table_result.schema
    job: LoadJob = client.load_table_from_uri(file_path, table, job_config=job_config)
    job.result()
    logging.info("job result is done.")
# [END upload_blob_from_gcs_tsv]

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
def download_blob_as_string(bucket_name, source_blob_name):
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

# [START byte_to_string]
def byte_to_string(bytes):
    """Convert byte data to String."""
    # The form is a string, but a byte
    # bytes = b"data ~ ~ ~ data"

    return ast.literal_eval(bytes.decode("utf-8"))
# [END byte_to_string]

# [START bigquery_table_exists]
def table_exists(table_id: str) -> None:

    client = bigquery.Client()

    # TODO(developer): Set table_id to the ID of the table to determine existence.
    # table_id = "your-project.your_dataset.your_table"

    try:
        client.get_table(table_id)  # Make an API request.
        logging.info("Table {} already exists.".format(table_id))
        return True

    except NotFound:
        logging.error("Table {} is not found.".format(table_id))
        return False
# [END bigquery_table_exists]

# [START bigquery_create_table]
def create_table(table_id: str, schema_list) -> None:

    # Construct a BigQuery client object.
    client = bigquery.Client()

    # TODO(developer): Set table_id to the ID of the table to create.
    # table_id = "your-project.your_dataset.your_table_name"

    schema = schema_list

    table = bigquery.Table(table_id, schema=schema)
    table = client.create_table(table)  # Make an API request.
    logging.info("Created table {}.{}.{}".format(table.project, table.dataset_id, table.table_id))
# [END bigquery_create_table]

# [START bigquery_make_schema]
def make_schema(blob_json, file_name):

    if file_name.find(Constants.JSON_FILE.value) > -1:
        blob_json = "[" + blob_json.replace("\n",",") + "]"
        blob_json = blob_json.replace(",]","]")
        df = pd.DataFrame(json.loads(blob_json))

    elif file_name.find(Constants.CSV_FILE.value) > -1:
        df = pd.read_csv(io.StringIO(blob_json), sep=",", low_memory=False)


    schema = []

    for key in df.keys():
        type = df[key].convert_dtypes().dtypes.name.upper() if df[key].dtypes == "object" else df[key].dtypes.name.upper()

        if type.find("FLOAT64") > -1: type = "FLOAT"
        elif type.find("INT64") > -1: type = "INTEGER"
        elif type.find("BOOL") > -1: type = "BOOLEAN"
        else: type = "STRING"
        if key.find("load_timestamp") > -1: type = "TIMESTAMP"

        schema.append(bigquery.SchemaField(key.replace("-","_"), type))

    return schema
# [END bigquery_make_schema]

# [START storage_delete_file]
def delete_blob(bucket_name, blob_name):
    """Deletes a blob from the bucket."""
    # bucket_name = "your-bucket-name"
    # blob_name = "your-object-name"

    storage_client = storage.Client()

    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.delete()
# [END storage_delete_file]

# [START pub_sub_publish]
def pub_sub_publish(project_id, topic_id, data):
    from google.cloud import pubsub_v1

    # TODO(developer)
    # project_id = "your-project-id"
    # topic_id = "your-topic-id"

    publisher = pubsub_v1.PublisherClient()
    # The `topic_path` method creates a fully qualified identifier
    # in the form `projects/{project_id}/topics/{topic_id}`
    topic_path = publisher.topic_path(project_id, topic_id)
    
    json_data = {
        "data_source": "google_cloud_storage",
        "destinationDatasetId": data.get("dataset_id"),
        "errorStatus": {
        },
        "params": {
            "destination_table_name_template": data.get("table_id"),
            "file_format": data.get("file_formant"),
            "write_disposition": "APPEND"
        },
        "state": data.get("state"),
        "step": "LOAD"
    }

    # Data must be a bytestring
    data = str(json_data).encode("utf-8")
    
    # When you publish a message, the client returns a future.
    future = publisher.publish(topic_path, data)
# [END pub_sub_publish]