# Internal dependencies
from transform import transform
from variables import GCS_BUCKET, BIGQUERY_DATASET, PREFIX, ETC
from module import MainModule, ErrorModule

def main(event, context):
    
    try:
        # Get data from cloud storage trigger event  
        extract_bucket_name = event['bucket']
        file_name = event['name']
        transform_bucket_name = GCS_BUCKET.LOAD_BUCKET_MANUAL.value
        
        # File name check
        errorModule = ErrorModule(file_name, BIGQUERY_DATASET.MEMBERADMIN.value)

        if errorModule._checker and file_name.find(PREFIX.MEMBERADMIN.value) > -1:
            module = MainModule()

            # Download GCS CSV File
            if file_name.find(ETC.CSV_FILE.value) > -1:    
                jsonStr = module.download_blob_as_string(extract_bucket_name, file_name)
                
            # JSON File Transformation
            upload_string = transform(jsonStr, file_name)

            # Column count and table schema type check
            errorModule.file_format_check(upload_string)

            if errorModule._checker:
        
                # JSON File Upload to GCS
                module.upload_blob_from_memory(transform_bucket_name, upload_string, file_name)  

                # Delete Extract File
                if module.exist_check_blob(transform_bucket_name, file_name):
                    module.delete_blob(extract_bucket_name, file_name)
                

    except Exception as e:
        print("Error message : " + e)

if __name__ == '__main__':
    event = {
        "bucket" : "mmse-etl-02-transform-manual-memberadmin-dev",
        "name" : "memberadmin_global_default_WTHDRL-CNTRY-SVC-FULL_20220530.csv"

        # "bucket" : "suro_test",
        # "name" : "flixmedia_global_default_AR-Desktop-QR-Report-TrafficSummary_20220727.csv"
    }
    main(event, None)
    