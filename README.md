# LGE GCP LOOKER Project (Korea)

LGE GCP and Looker Dashboard (April 2022 start)

There are 2 main parts of this project:

1. Conslidation of data feeds (17 data sources) into 1 GCP project and BigQuery
2. Consolidated data warehouse and data marts for Looker Dashboard

This repository deals with part 1, consolidation of data feeds into BigQuery.  

## Roadmap

- Data Source Discovery (SE)
    - Access Setup to sources, LGE environment

- Data Pipeline Design/Development
    - Focus on re-usability
    - Use core GCP services
    - De-couple ETL processes
    - Extraction of data will be the most work

- GCP Project and Environment Setup
    - Initial GCP project setup
    - BigQuery datasets and tables
    - Data pipeline services (Cloud Function, VM, GCS, PubSub, etc)
    - GCP Playbook

- Verification of data (Level 01 - raw data in BigQuery)
    - Level 1 : BigQuery datasets for raw data from data sources

- Build data transformations, warehouse and data marts (BI)
    - Level 2 : BigQuery datasets for transformed data
    - Level 3 : BigQuery datasets for to represent Data Warehouse
    - Level 4 : BigQuery datasets to represent data marts

## Directory and Files

