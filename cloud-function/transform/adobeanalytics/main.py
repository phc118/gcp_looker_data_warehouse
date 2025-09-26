# External dependencies
import os
import time

# Internal dependencies
from transform import transform_gz, transform_gz_list, transform_gz_pd, transform_tar_gz
from variables import Constants
from module import MainModule

TMP_DIR = '/tmp'
MAX_ROWS = 100000
# MAX_ROWS = 10000
# MAX_ROWS = 6
WAIT_SEC = 5

def main(event, context):

    try:
        # Get data from cloud storage trigger event
        extract_bucket_name = event['bucket']
        file_name = event['name']
        print("Input Bucket: {}".format(extract_bucket_name))
        print("GCS File: {}".format(file_name))

        transform_bucket_name = extract_bucket_name.split("-")[0] + Constants.TRANSFORM_BUCKET_NAME.value
        print("Output Bucket: {}".format(transform_bucket_name))

        module = MainModule()

        file_name_local = "{}/{}".format(TMP_DIR, os.path.basename(file_name))
        print("Local Temporaty File: {}".format(file_name_local))

        # tsv.gz File
        if file_name.find(Constants.TSV_GZ_FILE.value) > -1:
            # Download a file from GCS
            module.download_blob(extract_bucket_name, file_name, file_name_local)

            # Decompress the gz file and split its content into a list
            # upload_string_list = transform_gz_list(file_name_local, MAX_ROWS)
            upload_string_list = transform_gz_pd(file_name_local, MAX_ROWS)
            print("Split file number: {}".format(str(len(upload_string_list))))

            # Create output file name
            file_base_name = os.path.basename(file_name).split('_')[0]
            file_ts = os.path.basename(file_name).split('_')[1].replace('.gz', '')
            upload_file_name = "adobeanalytics___{}_{}".format(file_base_name, file_ts)

            # Upload tsv files to GCS
            for i, upload_string in enumerate(upload_string_list):
                upload_file_name_mod = upload_file_name.replace('.tsv', '-' + str(i) + '.tsv')
                module.upload_blob_from_memory_tsv(transform_bucket_name, upload_string, upload_file_name_mod)
                print("Uploaded file: {}".format(upload_file_name_mod))
                if i < len(upload_string_list) - 1:
                    print("Sleep {} sec".format(WAIT_SEC))
                    time.sleep(WAIT_SEC)

        # tar.gz File
        elif file_name.find(Constants.TAR_GZ_FILE.value) > -1:
            # Download a file from GCS
            module.download_blob(extract_bucket_name, file_name, file_name_local)

            # Compress File Transformation
            extract_dir = "{}/{}".format(TMP_DIR, "extract")
            file_list = transform_tar_gz(file_name_local, extract_dir)

            file_ts = os.path.basename(file_name).split('_')[1].replace('-lookup', '')

            # Upload tsv files to GCS
            for i, f in enumerate(file_list):
                if f.find("column_headers") > -1:
                    continue
                file = "{}/{}".format(extract_dir, f)
                upload_file_name = "adobeanalytics___{}_{}.tsv".format(f.replace('.tsv', '').replace('_', '-'), file_ts)
                print("Local File: {}".format(file))
                print("Upload File: {}".format(upload_file_name))
                module.upload_blob_from_filename_tsv(transform_bucket_name, file, upload_file_name)

        else:
            print("Not tsv.gz or tar.gz file: {}".format(file_name))

    except Exception as e:
        print(e)

if __name__ == '__main__':
    event = {
        "bucket" : "mmse-etl-02-transform-adobe-dev",
        "name" : "01-lgesaen_2022-07-22.tsv.gz"
        # "name" : "01-lgesaen_2022-07-22h30000.tsv.gz"
        # "name" : "01-lgesaen_2022-07-22h20.tsv.gz"
        # "name" : "lgesaen_2022-07-22-lookup_data.tar.gz"
    }
    main(event, None)
