# brightcove README

# use Brightcove analyitics API v1 - https://apis.support.brightcove.com/analytics/getting-started/overview-analytics-api-v1.html
# Brightcove access_token expires in 300 seconds(5 min), so ideally test the validity of the access token before make api calls
# If the access token is expired, request auth token API, then save access_token to GCP secret manager 
# we have to call API 2 times with Base URL(https://analytics.api.brightcove.com/v1) with different dimensions 
# iteraite above 2 API calls for the number of element in brightcove_acocunt.json using account_name as a parameter for API call