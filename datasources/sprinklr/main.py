import sys
import json
from datetime import datetime, timedelta, date, timezone, time
from dateutil.relativedelta import relativedelta
from zoneinfo import ZoneInfo
import requests

import google.auth
from googleapiclient import discovery
from google.oauth2 import service_account
from apiclient.http import MediaFileUpload

# Load config file
config = open('config.json', 'r')
configJson  = json.load(config)

# Set global variables
CLIENT_ID = configJson['auth']['clientId']
CLIENT_SECRET = configJson['auth']['clientSecret']
URL = configJson['apiUrl']
TEMPLATE_FILE_PATH = configJson['templateFilePath']
OUTPUT_FILE_PATH = configJson['outputFilePath']
TEMPLATE = configJson['template']

# TODO Implement to get access token from GCP Secret Manager
def getAccessToekn():
    """
    Get Access Token
    Param:

    Return:
        Access Token
    """

    return ""

def getRange(isoFormatDateTime, rangeCode):
    """
    Return date range in Unix time in ms
    Param:
        isoFormatDateTime
        rangeCode: 'd' for daily, 'w' for weekly or 'm' for monthly
    Return:
        Array of [start dt, end dt]
    """

    # Convert ISO type to Python datetime type
    dtUtc = datetime.fromisoformat(isoFormatDateTime.replace("Z", "+00:00"))
    print("{} - UTC".format(dtUtc))

    # Set timezone
    dtLocal = dtUtc.astimezone(ZoneInfo("Asia/Seoul"))

    # Extract date part from datetime
    dLocal = dtLocal.date()
    print("{} / {} - Local Timezone".format(dtLocal, dLocal))

    # Derive start and end date
    startDate =  dLocal + timedelta(days=-2)
    if "d" == rangeCode:
        startDate =  dLocal + timedelta(days=-2)
    elif "w" == rangeCode:
        startDate =  dLocal + timedelta(days=-7)
    elif "m" == rangeCode:
        startDate =  dLocal + relativedelta(months=-1)
    else:
        print("No support for {}".format(rangeCode))
    endDate = dLocal + timedelta(days=-1)
    print("{} - Start Date, {} - End Date".format(startDate, endDate))

    # Convert date type to datetime type
    startDateDt = datetime.combine(startDate, time())
    endDateDt = datetime.combine(endDate, time())
    print("{} - Start Date Time, {} - End Date Time".format(startDateDt, endDateDt))

    # Convert UNIX time in ms
    epoch = datetime.utcfromtimestamp(0)
    startDateUnixMs = (startDateDt - epoch).total_seconds() * 1000.0
    endDateUnixMs = (endDateDt - epoch).total_seconds() * 1000.0
    print("{} - Start Unix Time in MS, {} - End Unix Time in MS".format(startDateUnixMs, endDateUnixMs))

    return [startDateUnixMs, endDateUnixMs]

def generateParams(tmplateFile, dtRange):
    """
    Generate parameters for API call
    Param:
        tmplateFile: Templae file name with path
        dtRange: Date range in Unix time in ms
    Return:
        Paramenters
    """

    with open(tmplateFile) as f:
        jsonFile = f.read()

    jsonFile = jsonFile.replace("__TIMEFROM__", "{}".format(dtRange[0])).replace("__TIMETO__", "{}".format(dtRange[1]))
    # print(jsonFile)

    templateJson = json.loads(jsonFile)
    print("Json loaded")

    params = {}
    for jsonKey in templateJson:
        # print(jsonKey)
        params.setdefault(jsonKey, templateJson[jsonKey])

    print(params)

    return params

def extractByPost(apiPath, accessToken, params):
    """
    Extract data from the API
    Param:
        apiPath
        accessToken
        params
    Return:
        API response
    """

    url = "{}/{}".format(URL, apiPath)

    # Http Header
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer {}".format(accessToken),
        "Key": CLIENT_ID
    }

    return requests.post(url, json=params, headers=headers)

def extractByGet(apiPath, accessToken, params):
    """
    Extract data from the API
    Param:
        apiPath
        accessToken
        params
    Return:
        API response
    """

    url = "{}/{}".format(URL, apiPath)

    # Http Header
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer {}".format(accessToken),
        "Key": CLIENT_ID
    }

    return requests.get(url, params=params, headers=headers)

def storeInLocal(str, fileName):
    """
    Store data to a local file
    Param:
        str
        fileName
    Return:
        None
    """

    path = "{}/{}".format(OUTPUT_FILE_PATH, fileName)
    f = open(path, "w")
    json.dump(str, f)
    f.close()

def mainCF(event, context):
    """
    Entry point when this runs on Cloud Functions
    :param: event:
            context:
    :return: None
    """
    try:
        # Extract event values on parameter
        pubsubAttributes = event['attributes']
        print(pubsubAttributes)
        templateKey = pubsubAttributes['templateKey']
        rangeCode = TEMPLATE[templateKey]["rangeCode"]
        httpMethod = TEMPLATE[templateKey]["httpMethod"]
        apiPath = TEMPLATE[templateKey]["apiPath"]
        templateFile = TEMPLATE[templateKey]["templateFile"]
        outFile = TEMPLATE[templateKey]["outFile"]
        print("Template Key: {}, API Path: {}, Output File: {}".format(templateKey, apiPath, outFile))
        tmplateFileWithPath = "{}/{}".format(TEMPLATE_FILE_PATH, templateFile)
        print("Template File: {}".format(tmplateFileWithPath))
        print("Output File: {}/{}".format(OUTPUT_FILE_PATH, outFile))

        # Extract context values on parameter
        executeTs = datetime.now().astimezone(ZoneInfo("Asia/Seoul")).isoformat()
        print("Current Timestamp - {}".format(executeTs))
        if ("timestamp" in context.keys()) and (context["timestamp"]):
            executeTs = context["timestamp"]
            print("Use timestamp from the parameter")

        # Get date range
        dtRange = getRange(executeTs, rangeCode)

        # Generate API query parameters
        params = generateParams(tmplateFileWithPath, dtRange)

        # Get API Access Token
        # accessToken = getAccessToekn()
        accessToken = 'ggnFG/PNou7/ob665BfkZwGmm9sckniwfSIQK2dI5gplZTIxYWRmZWY2ZDFlMzlkMGZhNDg1ZTk2NjNkMWYzMA=='

        # Extract data from Sprinklar API
        response = None
        if "post" == httpMethod:
            response = extractByPost(apiPath, accessToken, params)
        elif "get" == httpMethod:
            response = extractByGet(apiPath, accessToken, params)
        else:
            print("No HTTP method is supported: {}".format(httpMethod))

        print(response.json())

        # Store the extracted data
        storeInLocal(response.json(), outFile)

    except Exception as e:
        print(e)

def main():
    """
    Main method for run locally
    :param: None
    :return: None
    """
    # Test values of parameters
    event = {
        "@type": "type.googleapis.com/google.pubsub.v1.PubsubMessage",
        "attributes": {
            # "templateKey": "31_engagement_reach_paid_ha"
            "templateKey": "30.bootstrap_partner_accounts"
            },
        "data": "SGVyZSBpcyBtZsXNzYWdl"
    }
    context = {
        "timestamp": "2022-04-09T17:56:12.975Z"
        # "timestamp": ""
    }

    mainCF(event, context)

if __name__ == '__main__':
    sys.exit(main())
