# External dependencies
import pandas as pd
import math
from io import StringIO 

# Internal dependencies
from module import TransformModule

# Transforming(CSV file to string)
def transform(csv_file, file_name:str):
    
    csv_file = csv_file.decode('utf-8')
    df = pd.read_csv(StringIO(csv_file), sep=",")
    
    module = TransformModule(df, file_name)
    df.columns = df.columns.str.replace('NPS ', 'NPS_')
    df.columns = df.columns.str.replace('.', '_')

    module.remove_specialchar_from_column_name()

    df['B1'] = df['B1'].str.replace(r'\n|\r|[^.0-9a-zA-Zㄱ-ㅎ가-힣_]', ' ')
    
    
    module.add_file_name()

    return df.to_csv(index=False)