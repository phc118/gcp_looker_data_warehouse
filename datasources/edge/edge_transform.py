"""
EdgeTransform - edge file transformations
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

# T of ETL, Step 2

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')


class EdgeTransform(BaseTransform):
    """sub class of BaseTransform"""

    def __init__(self, data_source):
        super().__init__(data_source)

    # override transform() function
    def transform(self, json, file_name):
        df = pd.json_normalize(json["data"], sep="_")
        
        if file_name.find("product") > -1:
            del df['attributes_imaging-compliance_items']
            del df['attributes_promotion_items']

        
        self._dataframe = df
        

        self.remove_specialchar_from_column_name(df)
        self._dataframe.columns = self._dataframe.columns.str.replace('-', '_', regex=True)
        if file_name.find("searchTerm_") > -1:

            SPECIAL_PROCESS = [ "attributesonline_store_search_results" ]
            
            for v in SPECIAL_PROCESS:
                for index, val in df[v].items():
                    aa : pd.Series = []
                    for iVal in val:
                        dt_dict = {}
                        for Ykey in iVal:
                            dt_dict.update({Ykey.replace("-","_") : iVal[Ykey]})
                        aa.append(dt_dict)
                    df[v][index] = aa

        if file_name.find("searchTermResults_") > -1:
            self._dataframe["search_term"] = json["search_term"]

        self.add_file_name()

        self.result = self.dataframe_to_json(df)


# END OF EdgeTransform

def main():

    load_dotenv()

    filec = File(script_dir + '/output/')
    output_file_list = filec.file_list()
    
    for file in output_file_list:

        transform = EdgeTransform(file)

        try: 
            
            filec._path = script_dir + "/output/" + file
            if not filec.check_directory():
                
                filec.read_local_file()
                
                transform.transform(json.loads(filec._jsonstr[0]), file)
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
