# <p align="center">Weather Data Project</p>
&emsp;This is an open source data engineering project that uses a simple and clean data pipeline. This weather pipeline will fetch a user defined location's weather, process it, store it as a file, and transform the data into a simple to read weather database.

## Data Source
&emsp;The source of the weather data comes from [Open-Meteo.com's Web API](https://open-meteo.com).  It provides comprehensive data both historical and future forecasts using over 30 weather models including NOAA.  The benefit of this open sourced web API is that it allows for customizability and flexiblity in the specific data to be retrieved and included in the data model.  For example, more than 40 detailed hourly variables such as wind, precipitation, snow, etc can be included in the data to be retrieved from the API. 
## Pipeline Design
&emsp;The Weather Data Project uses a Medallion architecture consisting of three layers: **Bronze** → **Silver** → **Gold**.  The first Bronze layer is the initial raw ingestion of data from the source data's API resulting in a *JSON* file.  The second Silver layer results in the data being filtered, cleaned, and joined into a clean *CSV* table.  Finally, the Gold layer creates a business ready model for analytics, queries optimized for dashboards and reporting.  The Gold layer output file will be a database *.db* file viewable on SQLite.        
&emsp;The benefit of this pipeline design is the organized and segmented steps as a result of the compartmentalization.  Each layer allows for easier debugging as the error can be islolated and pinpointed faster.  Addtionally, keeping the raw, untouched data in the Bronze layer separate from the cleaned Silver layer allows for easier troubleshooting since the issue can be isolated to one layer.  As a result, the data is cleaned and and validated step by step in an organized and structured manner.  The structured separate layers also provides flexibility and scalability as processing and data size can be adjusted per layer.
The first Bronze layer is the initial raw ingestion of data from the source data's API resulting in a *JSON* file.

<p align="center">
  <em>Figure 1. Temperature Table Schema Layout</em><br>
  <img src="schema1.png">
</p>  

## Pipeline Execution
**API ingestion** &rarr; **Data Cleaning** &rarr; **Parquet Output** &rarr; **SQL Loading** &rarr; **Logging** &rarr; **Config Files** &rarr; **Full Pipeline Orchestration**
#### 1. Prerequisites
* Install **GIT** for Windows = Allows connection with Github repos and its contents to fetch and retrieve files.
* Install **Requests** library by executing in terminal `pip install requests` =  Allows HTTP requests and interacting with web APIs.
* Install **Pandas** if needed by executing in terminal `pip install pandas`.
* Install **SQLite** for Windows =  Allows *.db* (database) file to be viewed & edited.
* Install **Logger** module in Python by executing in terminal `pip install logger` =  Allows to track events, diagnose errors, and monitor application behavior while a program runs. It serves as a structured, production-ready replacement for basic print() statements.

#### 2. Project Setup + Folder Structure

The folder on the local machine will be as follows:

WeatherDataProject  
 ┣ config  
 ┣ src  
 ┣ logs  
 ┣ data  
 &nbsp;&nbsp;&nbsp;┣ bronze  
 &nbsp;&nbsp;&nbsp;┣ silver  
 &nbsp;&nbsp;&nbsp;┗ gold   
 ┣ database  
 ┗ README.md


#### 3. Calling the Weather API + Error Handling  
#### 4. Data Cleaning + Transformations  
#### 5. Converting *CSV* to Parquet  
#### 6. Loading Data into a SQL Database  
<p align="center">
  <em>Figure 2. Temperature Database</em><br>
  <img src="schema2.png">
</p>

#### 7. Logging 
#### 8. Config Files 
#### 9. Pipeline Runner (mini DAG)  


## Project Reference


