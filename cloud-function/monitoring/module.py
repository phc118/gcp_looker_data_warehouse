from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import pandas as pd

class BigQuery(Exception):
    def __init__(self, project_id:str):
        self.msg = "storage error"
        self._project_id = project_id

    # Related to BigQuery Dataset
    # [START bigquery_create_dataset]
    def create_dataset(self, dataset_id: str, location:str) -> None:

        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set dataset_id to the ID of the dataset to create.
        # dataset_id = "{}.your_dataset".format(client.project)

        # Construct a full Dataset object to send to the API.
        dataset = bigquery.Dataset(dataset_id)

        # TODO(developer): Specify the geographic location where the dataset should reside.
        dataset.location = location

        # Send the dataset to the API for creation, with an explicit timeout.
        # Raises google.api_core.exceptions.Conflict if the Dataset already
        # exists within the project.
        dataset = client.create_dataset(dataset, timeout=30)  # Make an API request.
        print("Created dataset {}.{}".format(client.project, dataset.dataset_id))
    # [END bigquery_create_dataset]
        
    # [START bigquery_delete_dataset]
    def delete_dataset(self, dataset_id: str) -> None:
    
        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set model_id to the ID of the model to fetch.
        # dataset_id = 'your-project.your_dataset'

        # Use the delete_contents parameter to delete a dataset and its contents.
        # Use the not_found_ok parameter to not receive an error if the dataset has already been deleted.
        client.delete_dataset(dataset_id, delete_contents=True, not_found_ok=True)  # Make an API request.

        print("Deleted dataset '{}'.".format(dataset_id))
    # [END bigquery_delete_dataset]

    # [START bigquery_dataset_exists]
    def dataset_exists(self, dataset_id: str) -> None:
        
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set dataset_id to the ID of the dataset to determine existence.
        # dataset_id = "your-project.your_dataset"

        try:
            client.get_dataset(dataset_id)  # Make an API request.
            # print("Dataset {} already exists".format(dataset_id))
            return True
        except NotFound:
            # print("Dataset {} is not found".format(dataset_id))
            return False
    # [END bigquery_dataset_exists]

    # BigQuery Insert
    # [START bigquery_table_insert_rows]
    def table_insert_rows(self, table_id: str, row_array:list) -> None:
    
        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set table_id to the ID of table to append to.
        # table_id = "your-project.your_dataset.your_table"

        errors = client.insert_rows_json(table_id, row_array)  # Make an API request.
        if errors == []:
            print("NO ERROR")
            return ""
        else:
            print("ERROR")
            return errors
    # [END bigquery_table_insert_rows]

    # [START bigquery_error_reporting]
    def error_reporting(self, step:str, function_name:str, file_name:str, error_data:object, run_time:str):
    
        client = bigquery.Client(self._project_id)
        
        dataset_id = "0199_prod_lge_rd_meta"
        table_id = "error_monitoring"

        table_name = dataset_id + "." + table_id
        
        print(table_name)
        rows_to_insert = [{
            "datasource" : function_name.split("_")[0].split(".")[0],
            "step" : step,
            "function_name" : function_name,
            "file_name" : file_name, 
            "file_load_timestamp" : run_time, 
            "file_error" : error_data["error"], 
            "file_error_description" : error_data["description"]
        }]

        self.table_insert_rows(table_name, rows_to_insert)

    # [END bigquery_error_reporting]
    
    # Related to BigQuery Table
    # [START bigquery_query]
    def client_query(self, query_str:str) -> None:
        
        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        query = f"""{query_str}"""
        query_job = client.query(query)  # Make an API request.

        # print("The query data:")
        # for row in query_job:
        #     # Row values can be accessed by field name or index.
        #     print("name={}, count={}".format(row[0], row["total_people"]))

        return query_job
    # [END bigquery_query]

    # [START bigquery_copy_table]
    def copy_table(self, source_table_id: str, destination_table_id: str) -> None:

        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set source_table_id to the ID of the original table.
        # source_table_id = "your-project.source_dataset.source_table"

        # TODO(developer): Set destination_table_id to the ID of the destination table.
        # destination_table_id = "your-project.destination_dataset.destination_table"

        job = client.copy_table(source_table_id, destination_table_id)
        job.result()  # Wait for the job to complete.

        print("A copy of the table created.")
    # [END bigquery_copy_table]

    # [START bigquery_create_table]
    def create_table(self, table_id: str, schema:list) -> None:
    
        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set table_id to the ID of the table to create.
        # table_id = "your-project.your_dataset.your_table_name"


        table = bigquery.Table(table_id, schema=schema)
        table = client.create_table(table)  # Make an API request.
        print("Created table {}.{}.{}".format(table.project, table.dataset_id, table.table_id))
    # [END bigquery_create_table]
    
    # [START bigquery_list_tables]
    def list_tables(self, dataset_id: str) -> None:
    
        # Construct a BigQuery client object.
        client = bigquery.Client(self._project_id)

        # TODO(developer): Set dataset_id to the ID of the dataset that contains
        #                  the tables you are listing.
        # dataset_id = 'your-project.your_dataset'

        tables = client.list_tables(dataset_id)  # Make an API request.

        print("Tables contained in '{}':".format(dataset_id))
        # for table in tables:
        #     print("{}.{}.{}".format(table.project, table.dataset_id, table.table_id))

        return tables            
    # [END bigquery_list_tables]

    # [START bigquery_delete_table]
    def delete_table(table_id: str) -> None:
        
        # Construct a BigQuery client object.
        client = bigquery.Client()

        # TODO(developer): Set table_id to the ID of the table to fetch.
        # table_id = 'your-project.your_dataset.your_table'

        # If the table does not exist, delete_table raises
        # google.api_core.exceptions.NotFound unless not_found_ok is True.
        
        client.delete_table(table_id, not_found_ok=True)  # Make an API request.
        # print("Deleted table '{}'.".format(table_id))
    # [END bigquery_delete_table]
    
    # [START bigquery_get_table]
    def get_table(table_id: str) -> None:
    
        # Construct a BigQuery client object.
        client = bigquery.Client()

        # TODO(developer): Set table_id to the ID of the model to fetch.
        # table_id = 'your-project.your_dataset.your_table'

        table = client.get_table(table_id)  # Make an API request.

        # View table properties
        # print(
        #     "Got table '{}.{}.{}'.".format(table.project, table.dataset_id, table.table_id)
        # )
        # print("Table schema: {}".format(table.schema))
        # print("Table description: {}".format(table.description))
        # print("Table has {} rows".format(table.num_rows))

        return table
    # [END bigquery_get_table]

    # [START bigquery_table_exists]
    def table_exists(self, table_id:str) -> str:

        client = bigquery.Client(self._project_id)
        try:
            client.get_table(table_id)  # Make an API request.
            return True

        except NotFound:
            return False
    # [END bigquery_table_exists]