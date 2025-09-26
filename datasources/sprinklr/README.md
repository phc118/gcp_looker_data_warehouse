# README for sprinklr
# Authenticatiom: Sprinklr Access_token expires after 30days, so it calls refesh token API before use to get another set of access_token/refresh_token with 
#                 new 30 days of expiration period
#                 If refresh token API call fails with return code 400, that means we need to regenerate access token through browser(refer below instruction)
#                 https://developer.sprinklr.com/docs/read/authorize/OAuth_for_Customers
#
# APIs: we only use two type of APIs in this sciprt with end point: /api/v1/bootstrap/resources,  /api/v1/reports/query 
#       script read the list of API from sprinklr_api.json and iterate through
#       all request parameters are separately confgured in json files in /input
#       use this json and pass them into API request as a body