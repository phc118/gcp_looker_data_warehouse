import urllib, base64, json, sys
import requests
from requests.packages.urllib3.util.retry import Retry
import os
from google.cloud import secretmanager
import google_crc32c
from datetime import datetime, timedelta
from dotenv import load_dotenv

import logging

script_dir = os.path.dirname(os.path.realpath(__file__))
parent_dir = script_dir + "/.."
sys.path.insert(1, parent_dir)
from sharedmodules import DataSource

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=os.environ.get("LOGLEVEL", "INFO"), datefmt='%Y-%m-%d %H:%M:%S')

logging.info(f'BEGIN: {__file__}')

config_dir = script_dir + '/config'
data_dir = script_dir + '/data'

PRODUCT_URL = 'https://insights-api.clavistechnology.com/api/v2/products'
SEARCH_TERM_URL = 'https://insights-api.clavistechnology.com/api/v2/search-terms'
SEARCH_TERM_RESULTS_URL = 'https://insights-api.clavistechnology.com/api/v2/search-term-results'
MENU_RESULTS_URL = 'https://insights-api.clavistechnology.com/api/v2/menu-results'
MEDIA_RESULTS_URL = 'https://insights-api.clavistechnology.com/api/v2/media-results'


class Edge(DataSource):
    def __init__(self):
        super().__init__('edge','Edge long name')


    # Extract product data
    def get_product_data(self, key, accounts):

        logging.info('@@@ Product Start @@@')

        session = requests.Session()

        # sleep = backoff_factor * 2^(total - 1)
        retries = Retry(total=5, backoff_factor=4)
        session.mount(
            'https://', requests.adapters.HTTPAdapter(max_retries=retries))

        # Make URL for connecting to Edge
        headers = {
            'Authorization': f'Bearer {key}',
            'Accept': '*/*'
        }

        date = datetime.strftime(datetime.now() - timedelta(2), '%Y-%m-%d')

        instance_list = accounts
        for instance in instance_list:

            params = {
                'instance': instance['instance_code'],
                'filter[end-date]': date,
                'page[size]': 1000,
                'page[number]': 1,
                'include-competitor-data': 'true'
            }

            response = session.get(
                url=PRODUCT_URL, headers=headers, params=params)

            # Checking response status
            condition = True
            while condition:
                ###
                if response.ok:
                    data = response.text
                    result_dict = json.loads(data)

                    # Filename - country
                    country = instance['instance_code'].upper()

                    # Filename - category
                    category = 'product'

                    # Filename - additional
                    page_num = str(
                        result_dict['meta']['page']['number']).zfill(4)
                    additional = f'_{page_num}'

                    file_name = self.get_file_name(
                        self.short_name, country=country, category=category)
                    file_name_idx = file_name.find('.json')
                    file_name = file_name[:file_name_idx] + \
                        additional + file_name[file_name_idx:]

                    # Check whether data exists or not
                    if result_dict['data']:
                        with open(script_dir + '/output/' + file_name, "w") as outfile:
                            json.dump(result_dict, outfile)
                    else:
                        logging.info(f"no data : {category} {country}")

                    # Check whether need to pull next page report or not
                    if result_dict['links'].get('next'):
                        next_url = result_dict['links']['next']
                        response = session.get(url=next_url, headers=headers)
                    # If last page
                    else:
                        condition = False
                        logging.info(f'Product - {instance["instance_code"]}({instance["country"]}) : Extract Successful')
                else:
                    condition = False
                    logging.info(f'Product - {instance["instance_code"]}({instance["country"]}) : Extract Failed -> {response.status_code} {response.reason}')
                    self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"{category} {instance['instance_code']}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})

        session.close()

        logging.info('@@@ Product End @@@')


    # Extract media data
    def get_media_data(self, key, accounts):

        logging.info('@@@ Media Start @@@')

        session = requests.Session()

        # sleep = backoff_factor * 2^(total - 1)
        retries = Retry(total=4, backoff_factor=5)
        session.mount(
            'https://', requests.adapters.HTTPAdapter(max_retries=retries))

        # Make URL for connecting to Edge
        headers = {
            'Authorization': f'Bearer {key}',
            'Accept': '*/*'
        }

        date = datetime.strftime(datetime.now() - timedelta(2), '%Y-%m-%d')

        instance_list = accounts
        for instance in instance_list:

            params = {
                'instance': instance['instance_code'],
                'filter[report-date]': date,
                'page[size]': 1000,
                'page[number]': 1,
                'include-competitor-data': 'true'
            }

            response = session.get(url=MEDIA_RESULTS_URL,
                                   headers=headers, params=params)

            # Checking response status
            condition = True
            while condition:
                if response.ok:
                    data = response.text
                    result_dict = json.loads(data)

                    # Filename - country
                    country = instance['instance_code'].upper()

                    # Filename - category
                    category = 'mediaResults'

                    # Filename - additional
                    page_num = str(
                        result_dict['meta']['page']['number']).zfill(4)
                    additional = f'_{page_num}'

                    file_name = self.get_file_name(
                        self.short_name, country=country, category=category)
                    file_name_idx = file_name.find('.json')
                    file_name = file_name[:file_name_idx] + \
                        additional + file_name[file_name_idx:]

                    # Check whether data exists or not
                    if result_dict['data']:
                        with open(script_dir + '/output/' + file_name, "w") as outfile:
                            json.dump(result_dict, outfile)
                    else:
                        logging.info(f"no data : {category} {country}")

                    # Check whether need to pull next page report or not
                    if result_dict['links'].get('next'):
                        next_url = result_dict['links']['next']
                        response = session.get(url=next_url, headers=headers)
                    # If last page
                    else:
                        condition = False
                        logging.info(
                            f'Media Results - {instance["instance_code"]}({instance["country"]}) : Extract Successful')
                else:
                    condition = False
                    logging.info(
                        f'Media Results - {instance["instance_code"]}({instance["country"]}) : Extract Failed -> {response.status_code} {response.reason}')
                    self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"{category} {instance['instance_code']}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})
            
        session.close()

        logging.info('@@@ Media End @@@')


    # Extract search term data
    def get_search_term_data(self, key, accounts):

        logging.info('@@@ Search Term Start @@@')

        session = requests.Session()

        # sleep = backoff_factor * 2^(total - 1)
        retries = Retry(total=4, backoff_factor=5)
        session.mount(
            'https://', requests.adapters.HTTPAdapter(max_retries=retries))

        # Make URL for connecting to Edge
        headers = {
            'Authorization': f'Bearer {key}',
            'Accept': '*/*'
        }

        date = datetime.strftime(datetime.now() - timedelta(2), '%Y-%m-%d')

        instance_list = accounts
        for instance in instance_list:

            params = {
                'instance': instance['instance_code'],
                'filter[end-date]': date,
                'page[size]': 1000,
                'page[number]': 1,
                'include-competitor-data': 'true'
            }

            response = session.get(url=SEARCH_TERM_URL,
                                   headers=headers, params=params)

            # Checking response status
            condition = True
            # Saving search terms
            terms = []
            while condition:
                if response.ok:
                    data = response.text
                    result_dict = json.loads(data)

                    # Search term results
                    terms = [ ele['attributes']['search-term'] for ele in result_dict['data'] ]

                    # Get search term results data
                    self.get_search_term_result_data(date, instance, headers, session, terms)

                    # Filename - country
                    country = instance['instance_code'].upper()

                    # Filename - category
                    category = 'searchTerm'

                    # Filename - additional
                    page_num = str(
                        result_dict['meta']['page']['number']).zfill(4)
                    additional = f'_{page_num}'

                    file_name = self.get_file_name(
                        self.short_name, country=country, category=category)
                    file_name_idx = file_name.find('.json')
                    file_name = file_name[:file_name_idx] + \
                        additional + file_name[file_name_idx:]

                    
                    # Check whether data exists or not
                    if result_dict['data']:
                        with open(script_dir + '/output/' + file_name, "w") as outfile:
                            json.dump(result_dict, outfile)
                    else:
                        logging.info(f"no data : {category} {country}")

                    # Search term results
                    try:
                        for ele in result_dict['data']:
                            terms.append(ele['attributes']['search-term']) 
                    except Exception as e:
                        logging.info('error : ' + e)

                    # Check whether need to pull next page report or not
                    if result_dict['links'].get('next'):
                        next_url = result_dict['links']['next']
                        response = session.get(url=next_url, headers=headers)
                    # If last page
                    else:
                        condition = False
                        logging.info(
                            f'Search Term - {instance["instance_code"]}({instance["country"]}) : Extract Successful')
                else:
                    condition = False
                    logging.info(
                        f'Search Term - {instance["instance_code"]}({instance["country"]}) : Extract Failed -> {response.status_code} {response.reason}')
                    self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"{category} {instance['instance_code']}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})

        session.close()

        logging.info('@@@ Search Term End @@@')


    # Extract search term result data
    def get_search_term_result_data(self, date, instance, headers, session, terms):

        logging.info('@@ Search Term Results Start @@')

        for term in terms:

            params = {
                'instance': instance['instance_code'],
                'filter[report-date]': date,
                'filter[search-term]': term,
                'page[size]': 1000,
                'page[number]': 1,
                'include-competitor-data': 'true'
            }

            # Put rank type in params
            if instance['rank-type']:
                params['filter[rank-type]'] = instance['rank-type']

            response = session.get(
                url=SEARCH_TERM_RESULTS_URL, headers=headers, params=params)

            # Timestamp for unique term
            ts = str(datetime.now().timestamp()).replace('.', '-')

            # Checking response status
            condition = True
            while condition:
                if response.ok:
                    data = response.text
                    result_dict = json.loads(data)

                    # Add search term in json
                    result_dict['search_term'] = term

                    # Filename - country
                    country = instance['instance_code'].upper()

                    # Filename - category
                    category = 'searchTermResults'

                    # Filename - additional
                    page_num = str(
                        result_dict['meta']['page']['number']).zfill(4)
                    additional = f'_{ts}_{page_num}'

                    file_name = self.get_file_name(
                        self.short_name, country=country, category=category)
                    file_name_idx = file_name.find('.json')
                    file_name = file_name[:file_name_idx] + \
                        additional + file_name[file_name_idx:]

                    # Check whether data exists or not
                    if result_dict['data']:
                        with open(script_dir + '/output/' + file_name, "w") as outfile:
                            json.dump(result_dict, outfile)
                    else:
                        logging.info(f"no data : {category} {country} : {term}")

                    # Check whether need to pull next page report or not
                    if result_dict['links'].get('next'):
                        next_url = result_dict['links']['next']
                        response = session.get(url=next_url, headers=headers)
                    # If last page
                    else:
                        condition = False
                        logging.info(
                            f'  Search Term Results - {instance["instance_code"]}({instance["country"]}) [{term}] : Extract Successful')
                else:
                    condition = False
                    logging.info(
                        f'  Search Term Results - {instance["instance_code"]}({instance["country"]}) [{term}] : Extract Failed -> {response.status_code} {response.reason}')
                    self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"{category} {instance['instance_code']} : {term}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})

        session.close()

        logging.info('@@ Search Term Results End @@')


    # Extract menu data
    def get_menu_data(self, key, accounts):

        logging.info('@@@ Menu Start @@@')

        session = requests.Session()

        # sleep = backoff_factor * 2^(total - 1)
        retries = Retry(total=4, backoff_factor=5)
        session.mount(
            'https://', requests.adapters.HTTPAdapter(max_retries=retries))

        # Make URL for connecting to Edge
        headers = {
            'Authorization': f'Bearer {key}',
            'Accept': '*/*'
        }

        # Day dictionary for specific instance
        dayDict = {0: 'mon', 1: 'tue', 2: 'wed',
                   3: 'thu', 4: 'fri', 5: 'sat', 6: 'sun'}

        instance_list = accounts
        for instance in instance_list:

            if instance['day'] == dayDict[(datetime.today() - timedelta(2)).weekday()]:
                # Extract before 7days in each instance
                for dt in range(2, 9):

                    date = datetime.strftime(datetime.now() - timedelta(dt), '%Y-%m-%d')
                    params = {
                        'instance': instance['instance_code'],
                        'filter[report-date]': date,
                        'page[size]': 1000,
                        'page[number]': 1,
                        'include-competitor-data': 'true'
                    }

                    response = session.get(
                        url=MENU_RESULTS_URL, headers=headers, params=params)

                    # Checking response status
                    condition = True
                    while condition:
                        if response.ok:
                            data = response.text
                            result_dict = json.loads(data)

                            # Filename - country
                            country = instance['instance_code'].upper()

                            # Filename - category
                            category = 'menuResults'

                            # Filename - additional
                            page_num = str(
                                result_dict['meta']['page']['number']).zfill(4)
                            additional = f'_{page_num}_before{dt}'

                            file_name = self.get_file_name(
                                self.short_name, country=country, category=category)
                            file_name_idx = file_name.find('.json')
                            file_name = file_name[:file_name_idx] + \
                                additional + file_name[file_name_idx:]

                            # Check whether data exists or not
                            if result_dict['data']:
                                with open(script_dir + '/output/' + file_name, "w") as outfile:
                                    json.dump(result_dict, outfile)
                            else:
                                logging.info(f"no data : {category} {country}")

                            # Check whether need to pull next page report or not
                            if result_dict['links'].get('next'):
                                next_url = result_dict['links']['next']
                                response = session.get(
                                    url=next_url, headers=headers)
                            # If last page
                            else:
                                condition = False
                                logging.info(
                                    f'Menu Results - {instance["instance_code"]}({instance["country"]}) before{dt} : Extract Successful')
                        else:
                            condition = False
                            logging.info(
                                f'Menu Results - {instance["instance_code"]}({instance["country"]}) before{dt} : Extract Failed -> {response.status_code} {response.reason}')
                            self.error_reporting(os.environ['GCP_PROJECT_ID'], "EXTRACT", os.path.split(__file__)[1], f"{category} {instance['instance_code']}", {"error": response.reason, "description" : str(response.status) + ": " +response.reason})

        session.close()

        logging.info('@@@ Menu End @@@')


def main():
    
    logging.info("BEGIN: main()")
    
    edge = Edge()   
    edge.init_config(config_dir)
    
    CONFIG_FILE = edge.config_file
    CREDENTIAL_FILE = edge.cred_file
    ACCOUNT_FILE = edge.account_file

    acc = json.load(open(ACCOUNT_FILE))
    cred = json.load(open(CREDENTIAL_FILE))

    # Load environment variables from .env
    load_dotenv()

    key = edge.get_cloud_secret(os.environ['GCP_PROJECT_ID'] ,  cred['token'])

    edge.get_product_data(key, acc['product'])
    edge.get_search_term_data(key, acc['search'])
    edge.get_media_data(key, acc['media'])
    edge.get_menu_data(key, acc['menu'])

    logging.info("END: main()")

if __name__ == "__main__":
    main()

logging.info(f'BEGIN: {__file__}')

# end
