from crontab import CronTab
import os
import json
import logging
from dotenv import load_dotenv

load_dotenv()

def create_python_cron_job(user, path, script_name, frequency):
    logging.info(f"Creating cron job with user : {user}, file : {path+script_name} and frequency : {frequency}")
    cron = CronTab(user=user)
    job = cron.new(command='python '+ path + script_name)
    job.setall(frequency)
    cron.write()
    logging.info(f"Created cron job with user : {user}, file : {path+script_name} and frequency : {frequency}")

def main():

    # Login configuration
    logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')
    
    # Get API configuration json file
    with open(os.getenv('CONFIG_API')) as json_file:
        data = json.load(json_file)
    logging.info("The configuration API json file opened")

    # Create 2 cron jobs for each API
    # One for getting the data - every day at 01:00 am (UTC)
    # One for transform the data - every day at 02:00 am (UTC)
    for api_name in data['datasources']:
        create_python_cron_job(os.getenv('CRONTAB_USER'), os.getenv('PROJECT_FOLDER')+'datasources/'+api_name+'/',api_name+'.py', '0 1 * * *')
        create_python_cron_job(os.getenv('CRONTAB_USER'), os.getenv('PROJECT_FOLDER')+'datasources/'+api_name+'/',api_name+'_transform.py', '0 2 * * *')
    
    # Create a crontab job for pushing data into GCS - every 15 minutes
    create_python_cron_job(os.getenv('CRONTAB_USER'), os.getenv('PROJECT_FOLDER')+os.getenv('PUSH_FILES_TO_GCS_FOLDER'), 'push_data_to_gcs.py', '*/15 * * * *')

if __name__ == "__main__":
    main()