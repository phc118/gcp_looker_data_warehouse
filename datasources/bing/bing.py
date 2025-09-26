import urllib, base64, json, sys
import requests
from requests.packages.urllib3.util.retry import Retry
import os
from google.cloud import secretmanager
import google_crc32c
from dotenv import load_dotenv
from datetime import datetime
import logging

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import DataSource

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'

BING_URL = 'https://ssl.bing.com/webmaster/api.svc/json/GetQueryStats'

class Bing(DataSource):
    def __init__(self):
        super().__init__('bing','Bing long name')

    def getData(self, key, accounts):

        logging.info('### Bing Search Start ###')

        session = requests.Session()

        # sleep = backoff_factor * 2^(total - 1)
        retries = Retry(total=4, backoff_factor=5)
        session.mount('https://', requests.adapters.HTTPAdapter(max_retries=retries))
        
        instance_list = accounts
        for instance in instance_list:

            x_domain_full_name = instance['domain_full_name']
            x_domain_code = instance["domain_code"]
            
            logging.info(f'Domain Full Name={x_domain_full_name}')

            params = {
                    'siteUrl' : x_domain_full_name,
                    'apiKey' : key
                }

            response = session.get(url=BING_URL, params=params)

            str_log_msg_prefix = f'Bing Search- {x_domain_code}({x_domain_full_name})'
            
            # Checking response status
            if response.ok :
                data = response.text
                result_dict = json.loads( data )

                country = instance['domain_code'].upper()
                country = country.replace('_', '-')

                # Save in local
                file_name = self.get_file_name(self.short_name, country)

                if result_dict['d']:
                    with open(script_dir + '/output/' + file_name, "w") as outfile:
                        json.dump(result_dict, outfile)
                        logging.info(f'{str_log_msg_prefix} : Extract Successful')
                else:
                    logging.info(f"no data : {str_log_msg_prefix}")
            else:
                logging.error(f'{str_log_msg_prefix} : Extract Failed -> {response.status_code}')
                self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"bing {instance['instance_code']}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})

        session.close()
        logging.info('### Bing Search End ###')
        

def main():
    
    logging.info(f'BEGIN: main()')

    bing = Bing()   
    bing.init_config(config_dir)
    
    CONFIG_FILE = bing.config_file
    CREDENTIAL_FILE = bing.cred_file
    ACCOUNT_FILE = bing.account_file

    acc_list = json.load(open(ACCOUNT_FILE))
    cred_list = json.load(open(CREDENTIAL_FILE))

    # Load environment variables from .env
    load_dotenv()

    key = bing.get_cloud_secret(os.environ['GCP_PROJECT_ID'] ,  cred_list['api_key'])

    # extract only Wednesday
    if datetime.today().weekday()==2 :
        bing.getData(key, acc_list)
    else :
        logging.warning("Today is not an extraction day")
        
    logging.info("BEGIN: main()")

if __name__ == "__main__":
    main()
    
logging.info(f'END: {__file__}')
