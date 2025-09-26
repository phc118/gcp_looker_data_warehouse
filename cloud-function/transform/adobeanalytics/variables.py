import enum

class Constants(enum.Enum):
    JSON_FILE = ".json"
    CSV_FILE = ".csv"
    TSV_GZ_FILE = ".tsv.gz"
    TAR_GZ_FILE = ".tar.gz"
    TRANSFORM_BUCKET_NAME = "-etl-03-load-adobe-dev"
