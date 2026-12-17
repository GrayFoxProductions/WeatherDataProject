# <p align="center">Weather Data Project</p>
&emsp;This open-source data engineering project uses a clean pipeline to fetch weather data for a user-defined location, process and save it to a file, and transform it into an easy-to-query database.
## Data Source
&emsp;The source of the weather data comes from [Open-Meteo.com API](https://open-meteo.com).  It provides comprehensive data ,both historical and future forecasts, using over 30 weather models including NOAA.  The benefit of this open source API is that it allows for customizability and flexiblity in the specific data to be retrieved and included in the data model.  For example, more than 40 detailed hourly variables such as wind, precipitation, snow, etc can be included in the data to be retrieved from the API. 
## Pipeline Design
&emsp;The Weather Data Project uses a Medallion architecture consisting of three layers: **Bronze** → **Silver** → **Gold**.  The first Bronze layer is the initial raw ingestion of data from the source data's API resulting in a *JSON* file.  The second Silver layer results in the data being filtered, cleaned, and joined into a clean *CSV* table.  Finally, the Gold layer creates a business ready model for analytics optimized for dashboards and reporting.  The Gold layer output file will be a database *.db* file viewable on SQLite.        
&emsp;The benefit of this pipeline design is the organized and segmented steps as a result of the compartmentalization.  As the data moves up the layer, it increases in quality, reliability, and structure.  Each layer allows for easier debugging as any potential errors can be islolated and pinpointed faster.  Addtionally, keeping the raw, untouched data in the Bronze layer separate from the cleaned Silver layer allows for easier troubleshooting since the issue can be isolated to one layer.  As a result, the data is cleaned and and validated step by step in an organized and structured manner.  The structured separate layers also provides flexibility and scalability as processing due to changes in data size can be adjusted per layer.

## Pipeline Execution
**API ingestion** &rarr; **Data Cleaning** &rarr; **Parquet Output** &rarr; **SQL Loading** &rarr; **Logging** &rarr; **Config Files** &rarr; **Full Pipeline Orchestration**
### 1. Prerequisites
* Install **GIT** for Windows = Allows connection with Github repos and its contents to fetch and retrieve files.
* Install **Requests** library by executing in terminal `pip install requests` =  Allows HTTP requests and interacting with web APIs.
* Install **Pandas** if needed by executing in terminal `pip install pandas`.
* Install **PyArrow** library by executing in terminal `pip install pyarrow` = Used for reading, writing various file formats (*CSV*, *JSON*, *Parquet*)
* Install **SQLite** for Windows =  Allows *.db* (database) file to be viewed and run queries.
* Install **Logger** module in Python by executing in terminal `pip install logger` =  Allows to track events, diagnose errors, and monitor application behavior while a program runs. It serves as a structured, production-ready replacement for basic print() statements.


### 2. Project Setup + Folder Structure

&emsp;The core project folders on the local machine will be as follows:

WeatherDataProject  
 ┣ config  
 ┣ src  
 ┣ logs  
 ┣ data  
 &nbsp;&nbsp;&nbsp;┣ bronze  
 &nbsp;&nbsp;&nbsp;┣ silver  
 &nbsp;&nbsp;&nbsp;┗ gold   
 ┗ database  

In command prompt, type `git clone https://github.com/GrayFoxProductions/WeatherDataProject.git` to clone WeatherDataProject folders & files from the Github repository  


### 3. Bronze: Calling the Weather API + Error Handling  
&emsp;First step in the Bronze layer is to extract raw data from the source API.  The script *fetch_weather.py* will connect to the API, handle any errors, parse *JSON*, and save the raw *JSON* file to the Bronze folder.  

#### <ins>Code content & function</ins>
- `requests.get()` = Python method for calling API's
- `try/except` = Catches any errors if any errors occur when connecting to the API
- `response.json()` = For parsing *JSON*
- Script also dynamically saves the *JSON* file dated
- Contains modular functions `fetch_weather()` & `save_to_bronze()` which will be utilized for pipeline orchestration below
   
To execute this step, run `python src/fetch_weather.py` in command prompt.
### 4. Silver: Data Cleaning + Transformations  
&emsp;The second step; Silver layer will transform the raw *JSON* data into a cleaned *CSV* table.

<p align="center">
  <em>Figure 1. Temperature Table Schema Layout</em><br>
  <img src="schema1.png">
</p>  

#### <ins>Code content & function</ins>  
- Lists & Dicts = Creating rows
- *JSON* Parsing = Loads UTF-8 *JSON*, validates required hourly fields (time, temperature_2m), maps optional fields (defaulting to None with warnings), parses timestamps, adds city, and orders columns (ordered_cols).
- Modular functions = `get_latest_bronze_file`, `clean_weather`, `save_to_silver`
- Error handling = `ValueError` if data is missing or incorrect
- File handling = reading *JSON*&rarr;writing *CSV* `to_csv`
- Paths & folders = `pathlib.Path` & `mkdir` creates Silver folder if it doesn't exist

In command prompt, run `python src/transform_weather.py` to execute this step.
### 5. Gold: Converting *CSV* to Parquet  
&emsp;The third layer; Gold, results in the data becoming efficient, compressed, columnar, analytics-ready, and compatible to big data systems (PySpark, etc).  In this step, `to_parquet.py` script will convert the *CSV* file into *Parquet* format and save it into the Gold folder.  
#### <ins>Code content & function</ins>  
- To *Parquet* = `to_parquet` to convert *CSV* to *Parquet*
  
In command prompt, run `python src/load_to_sql.py`.  
### 6. Loading Data into a SQL Database  
&emsp;Now that the data has reached the Gold layer as a compressed *Parquet* file, `to_parquet.py` script will now create a weather table and insert the data.  The end result will be a *.db* file saved in the database folder.  Queries can be ran by opening the *.db* file in **SQLite**.
<p align="center">
  <em>Figure 2. Temperature Database</em><br>
  <img src="schema2.png">
</p>  

In command prompt, run `python src/to_parquet.py`.  

### 7. Logging  
&emsp;Logging functionality will ensure that the Weather Data Pipeline maintains its reliability and data quality.  The details within the log, in case of an event or failure, will provide insights:
- Did the pipeline run successfully?
- How many records(rows) were loaded?
- Did the API fail to respond?
- Is the database empty and why?

Each of the three pipeline scripts will include its own logger function and save a dated log file for every pipeline run in the logs folder.  

:3rd_place_medal:In the Bronze layer step, `fetch_weather.py` logs will record:  
&emsp;&emsp;◦ When the jobs starts  
&emsp;&emsp;◦ When the API connection occurs  
&emsp;&emsp;◦ When this script complete and succeeds  
&emsp;&emsp;◦ When this script fails  


:2nd_place_medal:In the Silver layer step, `transform_weather.py` logs will record:  
&emsp;&emsp;◦ Which and where the error occurred during the cleaning steps will be logged  



:1st_place_medal:In the Gold layer step (Creating a *.db* file and loading to SQLite), `load_to_sql.py` logs will record:  
&emsp;&emsp;◦ Which *CSV* file was loaded for accuracy  
&emsp;&emsp;◦ How many rows were inserted  
&emsp;&emsp;◦ Total row count in the *.db* file  
&emsp;&emsp;◦ Any errors in the loading process  

### 8. Full Pipeline Runner  
&emsp;The benefit of a Medallion Architecture is the compartmentalization of each step.  However, a single script can be used to run the full pipeline.  
`run_pipeline.py` executes each step sequentially producing the output files of **Bronze** → **Silver** → **Gold** layers.  


In command prompt, run `python src/run_pipeline.py`.
### 9. Config Files
&emsp;The city location can be changed as well as additional weather data can be added to the database. Additionally, `config.json` contains parameters to update folder location/names.  
<p align="center">
  <em>Figure 3. Config Parameters</em><br>
  <img src="configimage.png">
</p>  

Within `config.json`, change the city name + latitude/longitude to update the weather data location.  To add/remove weather data columns, enter in the weather variable name in the hourly variable list.  The exact weather variable name can be retrieved on the Open-Meteo's webpage as a new API URL is provided listing the exact column name of the newly selected variables.


## Relevant Files
    A. fetch_weather.py = Python script that achieves the Bronze layer step
    B. transform_weather.py = Python script that achieves the Silver layer step
    C. to_parquet.py = Python script that achieves the Gold layer step
    D. load_to_sql.py = Python script that uses the parquet file and loads it into a SQL database table
    E. setup_project.py = Script that can be run to automatically create the core project folders on the local machine
    F. run_pipeline.py = Python script that runs the full pipeline
    G. logger.py = Contains the logger module called by other scripts to enable the logging function
    H. config_loader.py = Contains the config module called by other scripts to enable the config function
    I. config.json = JSON file containing pipeline parameters that can be updated
## Project Reference  
This project was inspired and guided by [Hadil Hagar, Medium Blog: Real World Weather Data Pipeline](https://medium.com/@hagar101/learn-data-engineering-by-building-a-real-project-a-complete-weather-pipeline-python-sqlite-2e259bb736d2)

