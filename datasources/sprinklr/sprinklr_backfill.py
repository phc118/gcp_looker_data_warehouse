import http.client, urllib, base64, json, sys
from pickle import NONE, TRUE
import os
from google.cloud import secretmanager
from datetime import datetime, timedelta, time, date
from dotenv import load_dotenv
from pytz import timezone
import pytz
import re

import logging
from multiprocessing import Pool

# This is a python script to call sprinklr API

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import DataSource

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'
input_dir = script_dir + '/input'


URL_CMS = 'analytics.api.brightcove.com'
URL_OAUTH = 'api2.sprinklr.com'
URL_DATA = 'data.brightcove.com'
URL_SPRINKLR = 'api2.sprinklr.com'


class SprinklrBackfill(DataSource):
    def __init__(self):
        super().__init__('sprinklr','Sprinklr long name')

    # generate the oauth 2.0 token / refresh access token
    # save them in the secret manager
    def getAuthorized(self, client_id, client_secret, grantType, code='', refresh_token=''):
        
        logging.info('BEGIN: getAuthorized()')
        
        authorized = False
        conn = http.client.HTTPSConnection( URL_OAUTH)
        url =  "/oauth/token"
        # generate new access token
        if(grantType == "authorization_code"):
            params = {
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": "www.sprinklr.com",
                "grant_type": grantType,
                "code": code
            }
        # refresg access token
        elif(grantType == "refresh_token"):
            params = {
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": "www.sprinklr.com",
                "grant_type": grantType,
                "refresh_token": refresh_token
            }
        requestUrl = url + "?" + urllib.parse.urlencode(params)
        headersMap = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        conn.request("POST", requestUrl, headers=headersMap)
        response = conn.getresponse() 
        gcp_project_id = os.environ['GCP_PROJECT_ID']
        
        if response.status == 200:
            data = response.read()
            result = json.loads( data )
            # save access_token, refresh_token in secret manager
            self.add_secret_version(gcp_project_id , "GCP_SPRINKLR_ACCESS_TOKEN", result["access_token"])
            self.add_secret_version(gcp_project_id , "GCP_SPRINKLR_REFRESH_TOKEN", result["refresh_token"])
            authorized = True
        elif response.status == 401:
            # if we get a 401 it is most likely because the token is expired
            self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], "Authentication", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            raise Exception('API_CALL_ERROR 401' )
        elif response.status == 400:
            # refresh token is invalid
            # generate new access token with new 'code' from 
            #   https://api2.sprinklr.com/{{env}}/oauth/authorize?client_id={{apikey}}&response_type=code&redirect_uri={{redirect_uri}}
            # sprinklr.getAuthorized(client_id=client_id, client_secret=client_secret, grantType="authorization_code", code=code)
            self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], "Authentication", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            err_msg = f'please generate new access token with new CODE from'
            err_msg = err_msg + f'https://api2.sprinklr.com/{{env}}/oauth/authorize?'
            err_msg = err_msg + f'client_id={{apikey}}&response_type=code&redirect_uri={{redirect_uri}}'
            
            logging.error(err_msg)
            
            err_msg = f'API_CALL_ERROR 400: BAD REQUEST, LIKELY CAUSED BY INVALID REFRESH TOKEN\n'
            err_msg = err_msg + f'refresh_token: {refresh_token} \n'
            err_msg = err_msg + f'client_id: {client_id}\n'
            err_msg = err_msg + f'client_secret: {client_secret}'
            
            raise Exception(err_msg )
        else:
            self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], "Authentication", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            raise Exception('API_CALL_ERROR' + " error " + str(response.status))
        
        logging.info('END: getAuthorized()')

        return authorized

    # HTTP request
    def httpRequest(self, http_method, url, params='', header='', body='', file_name=''):
        
        logging.info('BEGIN: httpRequest()')
        gcp_project_id = os.environ['GCP_PROJECT_ID']
        conn = http.client.HTTPSConnection(URL_SPRINKLR)
        if(params != ''):
            requestUrl = url + "?" + urllib.parse.urlencode(params)
        else:
            requestUrl = url
            
        encoded_body = json.dumps(body, indent=2).encode('utf-8')
        conn.request(http_method, requestUrl, body=encoded_body, headers=header)
        response = conn.getresponse()
        if response.status == 200:
            data = response.read()
            result = json.loads( data )
            return result
        elif response.status == 401:
            # if we get a 401 it is most likely because the token is expired.
            err_msg = 'API_CALL_ERROR 401'
            logging.exception(err_msg)
            self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], file_name, {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            #raise Exception(err_msg)
        else:
            err_msg = 'API_CALL_ERROR' + " error " + str(response.status) 

            logging.exception(err_msg)
            self.error_reporting(gcp_project_id, "EXTRACT", os.path.split(__file__)[1], file_name, {"error": response.reason, "description" : str(response.status) + ": " +response.reason})            
            #raise Exception(err_msg )
        
        logging.info('END: httpRequest()')

    #request API with the specified sprinklr dashboard
    def reqeustSprinklr(self, api, target_date, access_token, client_id):
        headersMap = {
            "Authorization": "Bearer " + access_token,
            "Content-Type": api["content_type"],
            "key": client_id,
        }
        try:
            BODY_FILE = input_dir + '/' + api["file_name"]
            body = json.load(open(BODY_FILE))
        except Exception as e_obj:
            logging.exception("body file load failed: " + str(e_obj))

        #get file name for the result in .json
        try:
            cat_str = api["file_name"][3:-5].replace('_','-')
            s_file_name = sprinklr.get_file_name(sprinklr.short_name,category = cat_str)
            #replace the date with the backfill target date
            s_file_name = re.sub("[0-9]*.json", target_date.replace("-","")+".json", s_file_name)
            output_file = script_dir + "/output/" + s_file_name
        except Exception as e_obj:
            logging.exception("get file name failed: " + str(e_obj))

        #for API calling the list of account
        if(api["job_name"] == "Account"):
            result = sprinklr.httpRequest(api["call_method"], api["end_point"], params=body, header=headersMap, file_name=s_file_name)
            dicKeyName = list(result)[0]
        #for other API that require startDate and End Date
        else:
            #set startDate(-1 days from today), endDate(-0 days from today)
            startDate = datetime.combine(date.fromisoformat(target_date), time.min)
            endDate = datetime.combine(date.fromisoformat(target_date), time.max)
            
            #for KST time zone, set timezone to Asia/Seoul 
            body['startTime'] = pytz.timezone('Asia/Seoul').localize(startDate).timestamp() * 1000
            body['endTime'] = pytz.timezone('Asia/Seoul').localize(endDate).timestamp() * 1000
            
            result=sprinklr.httpRequest(api["call_method"], api["end_point"], header=headersMap, body=body, file_name=s_file_name)
            dicKeyName = list(result)[1] 
        # write result to json file
        try:            
            if(len(result[dicKeyName]) > 0):
                with open(output_file, "w") as outfile:
                    outfile.write(json.dumps(result))
                    log_msg = "sprinklr extract for " + str(api['file_name']) + " was successful  with " + str(len(result[dicKeyName])) + " records"
                    logging.info(log_msg)
                    logging.info(f"startTime: {body['startTime']} endTime: {body['endTime']}")
            else: 
                log_msg = "sprinklr extract for " + str(api['file_name']) + " was successful  but " + str(len(result[dicKeyName])) + " records"
                logging.info(log_msg)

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
        logging.error("Need to input right api type -> please refer the api job name in sprinklr_api.json, or you can type 'all'")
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
    CLIENT_ID = args[3]
    API_LIST = args[4]
    if(API_TYPE != 'all'):
        API_LIST = list(filter(lambda api: api.get('job_name') == API_TYPE, API_LIST))

    for api_type in API_LIST:
        sprinklr.reqeustSprinklr(api_type, BACKFILL_DATE, ACCESS_TOKEN, CLIENT_ID)


sprinklr = SprinklrBackfill()
sprinklr.init_config(config_dir)


def main():
    
    logging.info("BEGIN: main()")
    CONFIG_FILE = sprinklr.config_file
    CREDENTIAL_FILE = sprinklr.cred_file
    ACCOUNT_FILE = sprinklr.account_file
    API_FILE = sprinklr.api_file

    # load environment variables from .env
    load_dotenv()

    if ( os.path.isfile(CONFIG_FILE) ):
        logging.info(f'SUCCESS: found {CONFIG_FILE} ')
    else:
        logging.error(f'ERROR: {CONFIG_FILE} not found')
        exit(1)

    #load config files
    try :
        #accounts = json.load(open(ACCOUNT_FILE))
        config = json.load(open(CONFIG_FILE))
        api_list = json.load(open(API_FILE))
        cred = json.load(open(CREDENTIAL_FILE))
    except Exception as e_obj:
        logging.error("config file load failed: " + str(e_obj))


    # Gets the correct arguments entered by the user.
    args_list = backfill_check(sys.argv, api_list)

    this_gcp_proj_id = os.environ['GCP_PROJECT_ID']
    
    # get refresh_token, client_id, client_secret,code from GCP secret manager
    refresh_token = sprinklr.get_cloud_secret(this_gcp_proj_id ,  cred['refresh_token'])
    client_id = sprinklr.get_cloud_secret(this_gcp_proj_id ,  cred['client_id'])
    client_secret = sprinklr.get_cloud_secret(this_gcp_proj_id , cred['client_secret'])
    code = sprinklr.get_cloud_secret(this_gcp_proj_id ,  cred['code'])
    
    # get authorization by calling refresh access token
    # if it fails, generate the new access token
   
    authorized = sprinklr.getAuthorized(client_id=client_id, client_secret=client_secret, grantType="refresh_token", refresh_token=refresh_token)

    if(authorized):
        # get access token from secret manager
        access_token = sprinklr.get_cloud_secret(this_gcp_proj_id ,  "GCP_SPRINKLR_ACCESS_TOKEN")
        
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
            tmplist.append((api_type, date, access_token, client_id, api_list))

        # multi process: 1 process per day
        pool_range = ((end_datetime - start_datetime).days) + 1
        pool = Pool(pool_range)
        pool.map(multi_run_wrapper,tmplist)

    
                
    logging.info("END: main()")


if __name__ == "__main__":
    main()

logging.info(f'END: {__file__}')
