# External dependencies
import pandas as pd
from io import StringIO
import tarfile

# Internal dependencies
from module import TransformModule


# Transforming(CSV file to string)
def transform_gz(file_name:str):
    module = TransformModule(None, file_name)
    data_string = module.decompress_gz_as_string()
    return data_string

def transform_gz_list(file_name:str, max_line):
    module = TransformModule(None, file_name)
    string_list = module.decompress_gz_as_string_list(max_line)
    return string_list

def transform_tar_gz(file_name:str, output_dir:str):
    file_list = list()
    with tarfile.open(file_name, 'r') as tar:
        for mem in tar.getmembers():
            file_list.append(mem.name)
        tar.extractall(path=output_dir)

    return file_list

# Transforming(CSV file to string)
def transform_gz_pd(file_name:str, max_line):

    df = pd.read_csv(file_name, compression='gzip', header=None, sep='\t', encoding='ISO-8859-1', dtype=str, lineterminator='\n', on_bad_lines='warn', escapechar='\\')
    print("read file done.")
    module = TransformModule(df, file_name)
    string_list = module.split_as_string(max_line)

    return string_list
