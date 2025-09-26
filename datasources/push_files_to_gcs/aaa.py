# sample script
import http.client, urllib, base64, json, sys
import os
from google.cloud import secretmanager
import google_crc32c

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import GCPAuth

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'

PREFIX = 'aaa'
CONFIG_FILE = config_dir + '/' + PREFIX + '.json'
CREDENTIAL_FILE = config_dir + '/' + PREFIX+ '_cred.json'
ACCOUNT_FILE = config_dir + '/' + PREFIX + '_account.json'

# GCP project ID
os.environ['GCP_PROJECT_ID'] = 'se-korea-sandbox'

if ( os.path.isfile(CONFIG_FILE) ):
    print(f'SUCCESS: found {CONFIG_FILE} ')
else:
    print(f'ERROR: {CONFIG_FILE} not found')
    exit(1)


auth_obj = GCPAuth()

print("END")
