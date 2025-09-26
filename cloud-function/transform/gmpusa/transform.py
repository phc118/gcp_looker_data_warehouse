# External dependencies
import pandas as pd
from io import StringIO 

# Internal dependencies
from module import TransformModule
from variables import ETC

# Transforming(CSV file to string)
def transform(csv_file, file_name:str):
    
    csv_file = csv_file.decode(ETC.UTF_8.value)
    df = pd.read_csv(StringIO(csv_file), sep=",", low_memory=False)
    
    module = TransformModule(df, file_name)

    
    module.remove_specialchar_from_column_name()     
    module.add_file_name()
    
    if file_name.find("standard") > -1:
        if df["DV360CostAccountCurrency"].dtype == "int64": df["DV360CostAccountCurrency"] = df['DV360CostAccountCurrency'].fillna(0).astype(float)
        if df["DV360CostUSD"].dtype == "int64": df["DV360CostUSD"] = df['DV360CostUSD'].fillna(0).astype(float)
        

    return df.to_csv(index=False)