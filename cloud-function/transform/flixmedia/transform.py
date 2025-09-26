# External dependencies
import pandas as pd
from io import StringIO 

# Internal dependencies
from module import TransformModule
from variables import ETC

# Transforming(CSV file to string)
def transform(csv_file, file_name:str):
    try:
        csv_file = csv_file.decode(ETC.UTF_8.value)
    except Exception as e:
        csv_file = "\ufeff" + csv_file.decode(ETC.UTF_16.value)
    if csv_file.find("`") == 1:
        csv_file = csv_file.replace("\",\"", "\", \"")
        csv_file = csv_file.replace("`,`\"","\"")
        csv_file = csv_file.replace("`","\"")
        csv_file = csv_file.replace("\",\"", "\"|\"")
        
    
    else:
        csv_file = csv_file.replace("\",\"", "\"|\"")

        
    df = pd.read_csv(StringIO(csv_file), sep="|", low_memory=False, error_bad_lines=False)

    module = TransformModule(df, file_name)

    
    
    module.remove_specialchar_from_column_name()
    module.add_file_name()
    
    df = df.replace(r'\n', '', regex=True)
    
    if file_name.find("Product") > -1:
        if df["MiniSiteButtonClicks"].dtype == "float64": df["MiniSiteButtonClicks"] = df['MiniSiteButtonClicks'].fillna(0).astype(int)
        if df["VideoLoads"].dtype == "float64": df["VideoLoads"] = df['VideoLoads'].fillna(0).astype(int)
        
    return df.to_csv(index=False)