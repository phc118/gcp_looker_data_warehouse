import http.client, urllib, base64, json, sys
from pickle import NONE
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

import re
import logging
from multiprocessing import Pool

# This is a python script to test the CMS API.
# To use this script, edit the configuration file brightcove_oauth.txt
# with your brightcove account ID, and a client ID and client secret for
# an Oauth credential that has CMS API - Videos Read permission.
# You can find instructions on how to generate Oauth credentials
# https://apis.support.brightcove.com/cms/getting-started/practice-area-cms-api.html
# This script demonstrates how to refresh the access token
# in handling 401 - Unauthorized errors from the CMS API
# Because the Oauth tokens have a 300 second time to live,
# The refresh logic to handle 401 errors will be a normal part of runtime behavior.
# Note that the client_id and client_secret secure the access to the CMS API
# Therefore, it is not advisable to expose them to browsers. These are meant for
# server to server communication to obtain an access token.
# The access token can be exposed to the browser. Its limited permissions and expiry
# time make limit the duration and scope of its usage should it be observed in network

# traffic or obtained from a browser.

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import DataSource

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')


URL_CMS = 'analytics.api.brightcove.com'
URL_OAUTH = 'oauth.brightcove.com'
URL_DATA = 'data.brightcove.com'

token = ''

class BrightCoveBackfill(DataSource):
    def __init__(self):
        super().__init__('brightcove','BrightCove long name')

    # get the oauth 2.0 token
    def getAuthToken(self, client_id, client_secret):
        conn = http.client.HTTPSConnection( URL_OAUTH)
        url =  "/v4/access_token"
        params = {
            "grant_type": "client_credentials"
        }

        auth_key = client_id + ":" + client_secret
        auth_key_bytes = auth_key.encode('ascii')
        authString_base64 = base64.b64encode(auth_key_bytes)
        authString = authString_base64.decode('ascii')

        requestUrl = url + "?" + urllib.parse.urlencode(params)
        headersMap = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": "Basic " + authString
        }
        conn.request("POST", requestUrl, headers=headersMap)
        response = conn.getresponse()
        if response.status == 200:
            data = response.read()
            result = json.loads( data )
            self.add_secret_version(os.environ['GCP_PROJECT_ID'] , "GCP_BRIGHTCOVE_TOKEN", result["access_token"])
            return result["access_token"]
        else:
            self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], "authToken", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            return "authTokenError"

    # call analyitics API v1
    def getVideos(self, token , account, fields, file_name, target_date):
        
        logging.info("BEGIN: getVideos()")

        conn = http.client.HTTPSConnection(URL_CMS)
        url =  "/v1/data"
        params = {
            "dimensions":"video",
            "accounts": account,
            "limit": "1000",
            "fields": fields, 
            "format": "json",
            "from": target_date,
            "to": target_date
        }

        requestUrl = url + "?" + urllib.parse.urlencode(params)
        
        headersMap = {
            "Authorization": "Bearer " + token
        }
        
        logging.info(f'{requestUrl}')
        
        conn.request("GET", requestUrl, headers=headersMap)
        response = conn.getresponse()
        err_msg = ''
        
        if response.status == 200:
            data = response.read()
            result = json.loads( data )
            logging.info('HTTP_Status=200')
            return result
        elif response.status == 401:
            # if we get a 401 it is most likely because the token is expired.
            err_msg = 'API_CALL_ERROR 401, generating new token.'
            logging.exception(err_msg)
            self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], file_name, {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            raise Exception(err_msg )
        else:
            err_msg = 'API_CALL_ERROR' + " error " + str(response.status)
            logging.exception(err_msg)            
            self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], file_name, {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            raise Exception(err_msg)
        
        logging.info("END: getVideos()")
    
    def requestBrightCove(self, api, target_date, access_token, account):

        # for every report
        x_account_name = account["account_name"]
        logging.info(f'ACCOUNT NAME={x_account_name}')
        
        bc_job = api['job_name'].replace('_','-')
        bc_file = bright_cove.get_file_name(bright_cove.short_name, account_id=x_account_name, category=bc_job)
        #replace the date with the backfill target date
        bc_file = re.sub("[0-9]*.json", target_date.replace("-","")+".json", bc_file)
        output_file = script_dir + "/output/" + bc_file        
        job_account = str(api['job_name']) + '_' + str(account["account_name"])
        
        try:
            results = bright_cove.getVideos( access_token , x_account_name, api['fields'], bc_file, target_date)
            # write result to json file if the length is greater than 0

            if(results['item_count'] > 0):
                with open(output_file, "w") as outfile:
                    outfile.write(json.dumps(results))
                    logging.info("brightcove extract for " + job_account + ' was successful')
            else:
                    logging.info("brightcove extract for " + job_account + ' was successful but ' + str(results['item_count']) + ' records')
        except Exception as e_obj:
            logging.exception("json file write failed: " + str(e_obj))


        
#check the system argument that includes api_type, start_date, end_date
def backfill_check(args, api_list):
    # Argument Check
    
    if len(args) != 4:
        logging.error("Need valid argument (api_type, start_date, end_date)")
        sys.exit()
    
    api_type = args[1]
    start_date = args[2]
    end_date = args[3]
    reg_date_format = re.compile('^\d{4}\-\d{2}\-\d{2}$')

    args_err = 0

    # Valid report type check
    if len(list(filter(lambda api: api.get('job_name') == api_type, api_list))) == 0 and api_type != 'all':
        logging.error("Need to input right api type -> please refer the api job name in brightcove_api.json, or you can type 'all'")
        args_err = 1
    
    # Valid date format check
    if not reg_date_format.match(start_date) or not reg_date_format.match(end_date):
        logging.error("Need to input right date format -> YYYY-MM-DD")
        args_err = 1
    # Valid date range check
    else:
        start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
        end_datetime = datetime.strptime(end_date, "%Y-%m-%d")
        gap = (end_datetime - start_datetime).days
        if not (0 <= gap < 7) :
            logging.error("Extracted date interval must be within 7 days")
            args_err = 1

    if args_err == 1:
        sys.exit()
    else:
        return args


def multi_run_wrapper(args):
    API_TYPE = args[0]
    BACKFILL_DATE = args[1]
    ACCESS_TOKEN = args[2]
    API_LIST = args[3]
    ACCOUNTS = args[4]
    if(API_TYPE != 'all'):
        API_LIST = list(filter(lambda api: api.get('job_name') == API_TYPE, API_LIST))

    # make api requests with information from brightcove_api.json, brightcove_account.json
    # for every account  
    for api_type in API_LIST:
        for account in ACCOUNTS:
            bright_cove.requestBrightCove(api_type, BACKFILL_DATE, ACCESS_TOKEN, account)


bright_cove = BrightCoveBackfill()
bright_cove.init_config(config_dir)

def main():
    
    logging.info("BEGIN: main()")
    

    CONFIG_FILE = bright_cove.config_file
    CREDENTIAL_FILE = bright_cove.cred_file
    ACCOUNT_FILE = bright_cove.account_file
    API_FILE = bright_cove.api_file

    # load environment variables from .env
    load_dotenv()

    if ( os.path.isfile(CONFIG_FILE) ):
        logging.info(f'SUCCESS: found {CONFIG_FILE} ')
    else:
        logging.error(f'ERROR: {CONFIG_FILE} not found')
        exit(1)

    # get token, client_id, client_secret from GCP secret manager
    cred = bright_cove.load_cred_file(CREDENTIAL_FILE)

    
    token = cred['access_token']
    client_id = cred['client_id']
    client_secret = cred['client_secret']

    # load config files
    try :
        accounts = json.load(open(ACCOUNT_FILE))
        config = json.load(open(CONFIG_FILE))
        api_list = json.load(open(API_FILE))
    except Exception as e_obj:
        logging.error("config file load failed: " + e_obj)

    # get valid token
    token = bright_cove.getAuthToken(client_id, client_secret)

    # Gets the correct arguments entered by the user.
    args_list = backfill_check(sys.argv, api_list)

    # get system args 
    start_date = args_list[2]
    end_date = args_list[3]
    api_type = args_list[1]

    # 시작일, 종료일 datetime 으로 변환
    start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
    end_datetime = datetime.strptime(end_date, "%Y-%m-%d")

    date_list = []
    while start_datetime <= end_datetime:
        dates = start_datetime.strftime("%Y-%m-%d")
        date_list.append(dates)
        
        # 하루 더하기
        start_datetime += timedelta(days=1)

    start_datetime = datetime.strptime(start_date, "%Y-%m-%d")

    tmplist = []

    for date in date_list:
        tmplist.append((api_type, date, token, api_list, accounts))

    # multi process: 1 process per day
    pool_range = ((end_datetime - start_datetime).days) + 1
    pool = Pool(pool_range)
    pool.map(multi_run_wrapper,tmplist)

    logging.info("END: main()")


if __name__ == "__main__":
    main()

logging.info(f'END: {__file__}')
