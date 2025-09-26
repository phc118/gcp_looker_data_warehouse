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

        if file_name.find("skuexclusion") > -1:
            module = MainModule()

            # Download GCS CSV File
            if file_name.find(Constants.CSV_FILE.value) > -1:    
                jsonStr = module.download_blob_as_string(extract_bucket_name, file_name)
                
            # JSON File Transformation
            upload_string = transform(jsonStr, file_name)

            # JSON File Upload to GCS
            module.upload_blob_from_memory(transform_bucket_name, upload_string, file_name)  

            # Delete Extract File
            # if module.exist_check_blob(transform_bucket_name, file_name):
            #     module.delete_blob(extract_bucket_name, file_name)

    except Exception as e:
        print("Error message : " + e)

if __name__ == '__main__':
    event = {
        "bucket" : "mmse-etl-02-transform-manual-skuexclusion-dev",
        "name" : "skuexclusion_global_default_default_20220822.csv"
    }
    main(event, None)
    