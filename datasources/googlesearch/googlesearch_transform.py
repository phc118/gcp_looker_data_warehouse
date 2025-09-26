"""
GooglesearchTransform - google search file transformations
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

class GooglesearchTransform(BaseTransform):
    """sub class of BaseTransform"""

    def __init__(self, data_source):
        super().__init__(data_source)

    # override transform() function
    def transform(self, json):
        df = pd.DataFrame(json["rows"])

        for index, row in df.iterrows():
            if len(row['keys']) > 1:
                df.loc[index,'keyword'] = row['keys'][0]
                df.loc[index,'device'] = row['keys'][1]
            else:
                df.loc[index,'device'] = row['keys'][0]
         
        del df["keys"]
            
        self._dataframe = df
        
        self.remove_specialchar_from_column_name(df)
        
        self.add_file_name()
        self.result = self.dataframe_to_json(df)

# END OF GooglesearchTransform

def main():
    
    load_dotenv()
    
    filec = File(script_dir + '/output/')
    output_file_list = filec.file_list()

    for file in output_file_list:

        try: 
            transform = GooglesearchTransform(file)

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
    
logging.info(f'BEGIN: {__file__}')
