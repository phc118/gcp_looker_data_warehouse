"""
BrightcoveTransform - brightcove file transformations
"""
import json, sys, os
import pandas as pd
from dotenv import load_dotenv

import logging 

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules.utils import File
from sharedmodules import BaseTransform

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

# T of ETL, Step 2

class BrightcoveTransform(BaseTransform):
    """sub class of BaseTransform"""

    def __init__(self, data_source):
        super().__init__(data_source)

    # override transform() function
    def transform(self, json):
        df = pd.DataFrame(json["items"])
        
        self._dataframe = df
        
        self.remove_specialchar_from_column_name(df)       
        self.add_file_name()
        if len(df) > 0 and self._file_name.find("performance") > -1:
            df['videoengagement1'] = df['videoengagement1'].astype(float)
            df['videoengagement25'] = df['videoengagement25'].astype(float)
            df['videoengagement50'] = df['videoengagement50'].astype(float)
            df['videoengagement75'] = df['videoengagement75'].astype(float)
            df['videoengagement100'] = df['videoengagement100'].astype(float)
            df['videoview'] = df['videoview'].astype(float)

        self.result = self.dataframe_to_json(df)
            

# END OF BingTransform

def main():

    load_dotenv()

    filec = File(script_dir + "/output/")
    output_file_list = filec.file_list()
    
    for file in output_file_list:

        try: 
            transform = BrightcoveTransform(file)
            
            filec._path = script_dir + "/output/" + file
            if not filec.check_directory():
                
                filec.read_local_file()
                
                transform.transform(json.loads(filec._jsonstr[0]))
                filec._path = script_dir + "/output/transform/" + file
                filec.write_local_file(transform.result)
        except Exception as e:
            python_file_name = os.path.split(__file__)[1]
            error_data = transform.dir_to_errorobj(6) # Error when transforming

            transform.exception_handler(python_file_name, error_data)
            print(e)

if __name__ == "__main__":
    main()
    
logging.info(f'END: {__file__}')
