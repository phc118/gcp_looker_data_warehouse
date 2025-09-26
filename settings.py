import os
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')

os.environ['BASE_PATH'] = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path)

for k, v in list(os.environ.items()):
    if type(v) == str:
        os.environ[k] = str(v)
