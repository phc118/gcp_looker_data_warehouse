# Internal dependencies
from transform import transform
from variables import Constants
from module import MainModule



def main(event, context):
    
    try:
        # Get data from cloud storage trigger event  
        extract_bucket_name = event['bucket']
        file_name = event['name']
        transform_bucket_name = extract_bucket_name.split("-")[0] + Constants.TRANSFORM_BUCKET_NAME.value

        print(file_name)

        if file_name.find("concentrix") > -1:
            module = MainModule()

            # Download GCS CSV File
            if file_name.find(Constants.CSV_FILE.value) > -1:    
                jsonStr = module.download_blob_as_string(extract_bucket_name, file_name)
                
            # JSON File Transformation
            upload_string = transform(jsonStr, file_name)

            # JSON File Upload to GCS
            module.upload_blob_from_memory(transform_bucket_name, upload_string, file_name)

            # Send monitoring data - Pub/Sub publish
            module.pub_sub_publish({     
                "file_name" : file_name,
                "state" : "SUCCEEDED"
            })

            # Delete Extract File
            if module.exist_check_blob(transform_bucket_name, file_name):
                module.delete_blob(extract_bucket_name, file_name)

    except Exception as e:
        # Send monitoring data - Pub/Sub publish
        module.pub_sub_publish({     
            "file_name" : file_name,
            "state" : "FAILED"
        })

if __name__ == '__main__':
    event = {
        "bucket" : "01-extract",
        "name" : "concentrix/concentrix_global_default_LGcom-Reg-dashboard_20220704.csv"
    }
    main(event, None)
    