"""
Sample ads Ads API SDK for Python - DataSource
"""

"""Container for all plugable resource object logic used by the Ads API SDK."""

import dateutil.parser
import json
import os

from datetime import datetime
from sharedmodules.utils import format_time
from sharedmodules.enum import ENTITY, TRANSFORM
from sharedmodules.http import Request
from sharedmodules.cursor import Cursor
from sharedmodules.utils import extract_response_headers, FlattenParams
from sharedmodules.resource import Resource
from sharedmodules.report import Report

from sharedmodules.gcp_manager import GCPAuth
from sharedmodules.gcp_bq_manager import BigQuery


class DataSource(Resource):
    """Base class for all API resource objects."""
    _gcp_auth = GCPAuth()

    def __init__(self, short_name, long_name):
        self._short_name = short_name
        self._long_name = long_name

    def init_config(self, config_dir):
        prefix = self._short_name
        self.msg = "config vars"
        self.config_file = config_dir + '/' + prefix + '.json'
        self.cred_file = config_dir + '/' + prefix + '_cred.json'
        self.account_file = config_dir + '/' + prefix + '_account.json'
        self.api_file = config_dir + '/' + prefix + '_api.json'

    @property
    def account(self):
        return self._account

    @property
    def short_name(self):
        return self._short_name

    @property
    def long_name(self):
        return self._long_name


    def load_cred_file(self, cred_file):
        creds_dict = self._gcp_auth.loadSecret( cred_file )

        return creds_dict
    
    def get_cloud_secret(self, project_id, secret_id):
        
        return self._gcp_auth.getCloudSecret(project_id, secret_id)

    def add_secret_version(self, project_id, secret_id, payload):
        self._gcp_auth.addSecretVersion(project_id, secret_id, payload)

    def get_file_name(self, data_source, country='default',account_id='default',category='default'):
        self._report = Report(data_source, country, account_id, category)
        file_name = self._report.report_file_name
        return file_name

    def error_reporting(self, project_id, step, function_name, file_name, error_data):
        self._bigquery = BigQuery(project_id)
        self._bigquery.error_reporting(step, function_name, file_name, error_data)

# end
