
# Edge

Extract Clavistechnology Edge data. Extract a total of five types of raw data. 

#### Products
- Returns products. This endpoint also returns milestones and classifications within the meta section of its response.  
#### Media Results
- Returns media results. Each media result includes detailed media information.
#### Search Term
- Returns your search terms. Each search term includes the related online store search result for a given report date.
#### Search Term Results
- Returns search term results. Each search term result includes detailed search information as well as search scores. The user can request organic and paid search.
#### Menu Results
- Returns menu results. Each menu result includes detailed menu information.

## Documents

#### Get EDGE data

[EDGE DIGITAL SHELF](https://v3-clavis-insight.readme.io/) (Need to Login)
- [List Products](https://v3-clavis-insight.readme.io/reference/list-products)
- [List Search Terms](https://v3-clavis-insight.readme.io/reference/list-search-terms)
- [List Search Term Results](https://v3-clavis-insight.readme.io/reference/list-search-term-results)
- [List Media Results](https://v3-clavis-insight.readme.io/reference/list-media-results)
- [List Menu Results](https://v3-clavis-insight.readme.io/reference/list-menu-results)


## ETL Schedule

#### Products
- Extract data from the previous day every day.
#### Media Results
- Extract data from the previous day every day.
#### Search Term
- Extract data from the previous day every day.
#### Search Term Results
- Extract data from the previous day every day. Extracts data based on terms extracted from "Search Term".
#### Menu Results
- Gets the data for the corresponding instance on each day of the week. Because each instance is extracted once a week, it extracts data from the previous seven days.


## Managed as Secret manager

- EDGE Bearer Token
