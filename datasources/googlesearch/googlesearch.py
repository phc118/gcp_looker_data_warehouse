import http.client, urllib, base64, json, sys
import os
from google.cloud import secretmanager
import google_crc32c
from datetime import datetime, timedelta
from threading import Timer

import logging

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import DataSource

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'

class Googlesearch(DataSource):
    def __init__(self):
        super().__init__('googlesearch','Googlesearch long name')
        self.body = []

    def getService(self, secret, credential=None):

        logging.info(f'getService()')
        
        if secret == None and credential == None:
            logging.error('No secret and credential. Check secret manager.')
            exit(1)

        else:

            # Checking have credential or not
            if credential != None:
                
                credential_json = json.loads(credential)
                credential_cred = Credentials(
                    token=credential_json['token'],
                    refresh_token=credential_json['refresh_token'],
                    id_token=credential_json['id_token'],
                    token_uri=credential_json['token_uri'],
                    client_id=credential_json['client_id'],
                    client_secret=credential_json['client_secret'],
                    scopes=credential_json['scopes']
                )

                # Checking credential still available to use
                if credential_cred.valid :
                    return build('searchconsole', 'v1', credentials=credential_cred, cache_discovery=False)

            # Need to reissue the credential manually
            def program_off_no_input():
                self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], "Authentication", {"error": "Credential 재발급 필요", "description" : "prompt를 통한 Credential 재발급 필요"})
                raise Exception('Need to reissue the credential manually. Program off automatically.')

            t = Timer(60, program_off_no_input)
            t.start()
            logging.info('If there is no input in console within 60 seconds, it automatically program off.')
            answer = input('Please enter any value in the console : ')
            t.cancel()

            # Run this code if need to get new credential
            secret_dict = json.loads(secret)

            # Store the client secret JSON type file for using InstalledAppFlow.
            secret_local_path = script_dir + "/gsc_secret.json"
            
            with open(secret_local_path,"w") as f:
                json.dump(secret_dict, f)

            # Ready for get credential
            auth_flow = InstalledAppFlow.from_client_secrets_file(
                secret_local_path,
                scopes=['https://www.googleapis.com/auth/webmasters.readonly']
            )

            # After using client secret, Remove the client secret.
            os.remove(secret_local_path)

            # Need to get credentials in Google Account Page with Google Account which have access to GSC
            try:
                auth_flow.run_local_server()
            except Exception as e_obj:
                self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], "Authentication", {"error": "Credential 재발급 과정 오류", "description" : "구글 계정 페이지 내 oauth 오류"})
                logging.error(e_obj)
                logging.error('Please restart this program.')
                exit(1)

            credential_cred = auth_flow.credentials
            logging.info(credential_cred)
            serialized = {
                'token': credential_cred.token,
                'refresh_token': credential_cred.refresh_token,
                'id_token': credential_cred.id_token,
                'token_uri': credential_cred.token_uri,
                'client_id': credential_cred.client_id,
                'client_secret': credential_cred.client_secret,
                'scopes': credential_cred.scopes
            }

            credential_str = json.dumps(serialized)
            
            # Upload credential in secret manager
            self.add_secret_version(os.environ['GCP_PROJECT_ID'] , "GCP_GOOGLESEARCH_CREDENTIAL", credential_str)

            return build(serviceName='searchconsole', version='v1', credentials=credential_cred, cache_discovery=False)

    def setBody(from_client_secrets_file):
        # Extract 7days ago data(22.12.02)
        date = datetime.strftime(datetime.now() - timedelta(7), '%Y-%m-%d')
        
        logging.info(f'setBody()')
        
        total_device_raw = {
            "startDate": date,
            "endDate": date,
            "dimensions": [
                'device'
            ],
            "type": 'web',
            "dimensionFilterGroups": [],
            "aggregationType": None,
            "rowLimit": 1000,
            "startRow": 0
        }

        device_raw = {
            "startDate": date,
            "endDate": date,
            "dimensions": [
                'query',
                'device'
            ],
            "type": 'web',
            "dimensionFilterGroups": [],
            "aggregationType": 'byProperty',
            "rowLimit": 1000,
            "startRow": 0
        }

        result = {}
        result['total_device_raw'] = total_device_raw
        result['device_raw'] = device_raw 

        return result


def main():
    
    logging.info(f'BEGIN: main()')
            
    gsc = Googlesearch()

    gsc.init_config(config_dir)
    
    CONFIG_FILE = gsc.config_file
    CREDENTIAL_FILE = gsc.cred_file
    ACCOUNT_FILE = gsc.account_file

    # Load environment variables from .env
    load_dotenv()

    secret = credential = None
    gcp_project_id = os.environ['GCP_PROJECT_ID']
    try:
        secret = gsc.get_cloud_secret(gcp_project_id ,  "GCP_GOOGLESEARCH_CLIENT_SECRET")
        credential = gsc.get_cloud_secret(gcp_project_id ,  "GCP_GOOGLESEARCH_CREDENTIAL")
    except Exception as e_obj:
        logging.error("There's no secret or credential")

    gsc_svc_obj = gsc.getService(secret, credential)

    accountsFile = open(ACCOUNT_FILE)
    accounts = json.load(accountsFile)

    for account in accounts:
        flag = account['use_flag']
        if flag != 'Y':
            continue
        country = account['domain_code'].upper()
        country = country.replace('_', '-')
        logging.info(f'country={country}')
        body_dict = gsc.setBody()

        try:
            for key, value in body_dict.items():
                category = key.replace('_','-')
                
                # When Protocol is https
                if account['domain_full_name'].startswith('https'):
                    categoty_suffix = '-https'
                # When Protocol is http
                elif account['domain_full_name'].startswith('http'):
                    categoty_suffix = '-http'
                else:
                    categoty_suffix = '-other'
                category = category + categoty_suffix
                
                # Execute query
                result_dict = gsc_svc_obj.searchanalytics().query(siteUrl=account['domain_full_name'], body=value).execute()
                file_name = gsc.get_file_name(gsc.short_name, country=country, category=category)

                # Save in local
                output_file = script_dir + '/output/' + file_name
                
                if result_dict and 'rows' in result_dict:
                    with open(output_file, "w") as outfile:
                        json.dump(result_dict, outfile)
                else:
                    logging.info(f"no data : {key} {account['domain_full_name']}")
                    
        except Exception as e_obj:
            gsc.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], f"Query {country}", {"error": "파일 추출 오류", "description" : f"searchanalytics().query().execute() 오류 발생"})
            logging.error("There's an issue with extract data : " + account['domain_full_name'])
            logging.exception(e_obj)
            
    logging.info(f'END: main()')


if __name__ == "__main__":
    main()

logging.info(f'END: {__file__}')
