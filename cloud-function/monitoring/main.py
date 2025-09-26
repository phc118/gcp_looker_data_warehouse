import base64, json, os, ast
from module import BigQuery

def monitoring(data, project_id):

    dataTransferCheck = False

    state = data.get("state")

    print(data)

    if data.get("runTime"):

        dataTransferCheck = True
        print(data.get("runTime"))

    program = "Bigquery Data Transfer Service"
    file_name = ""
    run_time = ""

    error_data = {
        "error" : "파일 업로드 오류"
    }

    if dataTransferCheck: 
        if data.get("params").get("data_path_template"):
            file_name = data.get("params").get("data_path_template").split("/")[3]
            
        if data.get("errorStatus").get("message"):
            error_data["description"] = data.get("errorStatus").get("message")

        if data.get("runTime"):
            runtime = data.get("runTime")

        _bigquery = BigQuery(project_id)
        _bigquery.error_reporting("LOAD", program, file_name, error_data, run_time)




    # {
    #     "dataSourceId": "google_cloud_storage",
    #     "destinationDatasetId": "0143_prod_lge_rd_nps",
    #     "emailPreferences": {

    #     },
    #     "endTime": "2022-12-08T04:21:55.2329Z",
    #     "errorStatus": {
    #         "code": 3,
    #         "message": "Error while reading data, error message: Could not parse 'Status' as INT64 for field ResponseType (position 2) starting at location 0 with message 'Unable to parse' File: gs://mmse-etl-03-load-manual-dev/nps_global_default_non-purchase_2022-12-07_004551.csv; JobID: 695996131922:bqts_638e0670-0000-2730-a2aa-089e082407ac"
    #     },
    #     "name": "projects/695996131922/locations/asia-northeast3/transferConfigs/638e07d5-0000-2638-b32c-089e083147c0/runs/638e34bb-0000-257c-82fd-089e082f95b4",
    #     "notificationPubsubTopic": "projects/se-korea-sandbox/topics/test",
    #     "params": {
    #         "data_path_template": "gs://mmse-etl-03-load-manual-dev/nps_global_default_non-purchase_2022-12-07_004551.csv",
    #         "delete_source_files": true,
    #         "destination_table_name_template": "non-purchase",
    #         "field_delimiter": ",",
    #         "file_format": "CSV",
    #         "ignore_unknown_values": true,
    #         "max_bad_records": "0",
    #         "skip_leading_rows": "0",
    #         "write_disposition": "APPEND"
    #     },
    #     "runTime": "2022-12-08T04:20:38.842Z",
    #     "scheduleTime": "2022-12-08T04:20:40.089186Z",
    #     "startTime": "2022-12-08T04:20:40.804103Z",
    #     "state": "FAILED",
    #     "updateTime": "2022-12-08T04:21:55.232919Z",
    #     "userId": "4193176144430654470"
    # }

    # rows_to_insert = [{
    #         "datasource" : function_name.split("_")[0].split(".")[0],
    #         "step" : step,
    #         "function_name" : function_name,
    #         "file_name" : file_name, 
    #         "file_load_timestamp" : str(pd.to_datetime('today')), 
    #         "file_error" : error_data["error"], 
    #         "file_error_description" : error_data["description"]
    #     }]
    
    #     pub_sub_publish(project_id, topic, {
    #         "dataset_id" : dataset_id,
    #         "table_id" : table_id,
    #         "file_formant" : "CSV",
    #         "state" : "SUCCEEDED"
    #     })
    # if data.get("dataSourceId"): 
    #     series.metric.labels["data_source_id"] = data.get("dataSourceId")
    # if data.get("destinationDatasetId"): 
    #     series.metric.labels["destination_dataset_id"] = data.get("destinationDatasetId")
    # if data.get("params").get("destination_table_name_template"): 
    #     series.metric.labels["destination_table_name"] = data.get("params").get("destination_table_name_template")
    # if data.get("params").get("file_format"): 
    #     series.metric.labels["file_format"] = data.get("params").get("file_format")
    
    # if data.get("params").get("file_name"):
    #     series.metric.labels["file_name"] = data.get("params").get("file_name")
    # if data.get("step"):
    #     series.metric.labels["step"] = data.get("step")
    # if data.get("schedule"):
    #     series.metric.labels["step"] = "LOAD"
        
    # series.metric.labels["state"] = state
    
    # interval = monitoring_v3.TimeInterval()

    # now = time.time()
    # seconds = int(now)
    # nanos = int((now - seconds) * 10 ** 9)
    # interval = monitoring_v3.TimeInterval({
    #     "end_time" : {
    #         "seconds": seconds, "nanos": nanos
    #     }
    # })
    # if data.get("state") == "SUCCEEDED" : 
    #     point = monitoring_v3.Point({"interval": interval, "value": {"int64_value": 2 }})
    # else:
    #     point = monitoring_v3.Point({"interval": interval, "value": {"int64_value": 0 }})

    #     series.metric.labels["error_code"] = str(data.get("errorStatus").get("code"))
    #     series.metric.labels["error_description"] = data.get("errorStatus").get("message")

    # series.points = [point]
    # client.create_time_series(name=project_name, time_series=[series])

def main(event, context):

    try:

        message = base64.b64decode(event['data']).decode('utf-8')
        
        if message.count("'") > 4: 
            data = ast.literal_eval(message)
        else:
            data = json.loads(message)
        
        project_id = os.environ.get('PROJECT_ID')
        
        monitoring(data, project_id)
        
    except Exception as e:
        print(e)

if __name__ == '__main__':
    print(1)

    