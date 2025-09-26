"""
SprinklrTransform - sprinklr file transformations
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

class SprinklrTransform(BaseTransform):
    """sub class of BaseTransform"""

    def __init__(self, data_source):
        super().__init__(data_source)

    # override transform() function
    def transform(self, json, file):
        
        if file.find("PARTNER-ACCOUNT") > -1:
            if file.find("PARTNER-ACCOUNT-GROUPS") > -1:
                df = pd.DataFrame(json["PARTNER_ACCOUNT_GROUPS"])
                
                # clientCustomProperties, partnerCustomProperties 별도 처리
                SPECIAL_PROCESS = [ "clientCustomProperties", "partnerCustomProperties" ]
                
                for v in SPECIAL_PROCESS:
                    for index, val in df[v].items():
                        if type(val) != float:
                            for Ykey, Yval in val.items(): df[v][index] = { "key" : Ykey, "values" : Yval }
            else : 
                df = pd.DataFrame(json["PARTNER_ACCOUNTS"])

                SPECIAL_PROCESS = [ "partnerCustomProperties" ]
                for v in SPECIAL_PROCESS:
                    for index, val in df[v].items():
                        if type(val) != float:
                            df[v][index] = [];
                            for yKey, yVal in val.items(): df[v][index].append({ "key" : yKey, "values" : yVal })


                SPECIAL_PROCESS_2 = [ "customProperties" ]
                for v in SPECIAL_PROCESS_2:
                    for index, val in df[v].items():
                        if type(val) != float:
                            for yKey, yVal in val.items():
                                if yKey.find("mappedCustomProperties") > -1:
                                    df[v][index][yKey] = [];
                                    for zKey, zVal in yVal.items(): df[v][index][yKey].append({ "key" : zKey, "values" : zVal })

                    
        else:
            df = pd.DataFrame(json["rows"])
            # 열 이름 변경 기존 0,1,2,3,4 > ACCOUNT_ID..

            for idx, column in df.iteritems():
                df = df.rename(columns={column.name: json['headings'][idx]})

        self._dataframe = df

        
        self.remove_specialchar_from_column_name(df)    
        self.add_file_name()
        self.result = self.dataframe_to_json(df)


# END OF SprinklrTransform

def main():
    
    load_dotenv()

    filec = File(script_dir + '/output/')
    output_file_list = filec.file_list()
    
    for file in output_file_list:

        try: 
            transform = SprinklrTransform(file)
            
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
