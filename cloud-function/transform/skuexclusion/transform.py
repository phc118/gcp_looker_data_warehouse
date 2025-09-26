# External dependencies
import pandas as pd
from io import StringIO 

# Internal dependencies
from module import TransformModule

# Transforming(CSV file to string)
def transform(csv_file, file_name:str):
    
    csv_file = csv_file.decode('utf-8')
    df = pd.read_csv(StringIO(csv_file), sep=",", low_memory=False)
    
    module = TransformModule(df, file_name)

    
    module.remove_specialchar_from_column_name()     
    module.add_file_name()
    
    return df.to_csv(index=False)