"""
ManualTransform - parent class for all manual file transformations
"""
import json

from datetime import datetime

from sharedmodules.basetransform import BaseTransform

# T of ETL, Step 2

class ManualTransform(BaseTransform):
    """sub class of BaseTransform"""

    def __init__(self, data_source):
        super().__init__(data_source)

    # override transform() function
    def transform(self):
        upload_data = ''


# END OF ManualTransform
