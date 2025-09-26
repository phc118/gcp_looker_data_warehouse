
# Google Search

Extract Google search data using the "Google Search Console API".

The data are about "Total Device Query" and "Device Query".

Before the extract work, this program checks the Google API Credentials whether it's available or not. 
If credentials need to renew manually, you can manually run the program to renew your credentials.

Please refer to the documents attached below if you want to know more detail.


## Documents

#### Query google search data

[Google Search Console API](https://developers.google.com/webmaster-tools)
- [SearchAnalytics](https://developers.google.com/webmaster-tools/v1/searchanalytics)


#### oauth2.0 for Google API
[Google oauth2.0](https://developers.google.com/identity/protocols/oauth2)


## ETL Schedule

Daily pull of Google search data 3 days ago as of extraction date


## Managed as Secret manager

- Google Installed Client Secret
- Google API Credentials
