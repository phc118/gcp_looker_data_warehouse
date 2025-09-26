"""
Report output files
"""

"""Container for all plugable resource object logic used by the Ads API SDK."""

import dateutil.parser
import json

from datetime import datetime
from sharedmodules.resource import Resource

nowdt = datetime.now().strftime("%Y%m%d")


class Report(Resource):
    """Base class for all Report objects."""

    # _data_source is an obect of DataSource 
    
    def __init__(self, data_source, country='default',account_id='default',category='default',report_date=nowdt):
        self._data_source = data_source
        self._country = country
        self._account_id = account_id
        self._category = category
        self._report_date = report_date

    @property
    def data_source(self):
        return self._data_source

    @property
    def report_name(self):
        return self._report_name
    
    @property
    def long_name(self):
        return self._long_name
    
    @property
    def report_file_name(self):
        prefix = self._data_source
        s_country = self._country
        s_account = self._account_id
        s_cat = self._category
        s_r_date = self._report_date
        return f'{prefix}_{s_country}_{s_account}_{s_cat}_{s_r_date}.json'

# end
