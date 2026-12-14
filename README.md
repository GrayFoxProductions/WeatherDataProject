# <p align="center">Weather Data Project</p>
&emsp;This open-source data engineering project uses a clean pipeline to fetch weather data for a user-defined location, process and save it to a file, and transform it into an easy-to-query database.
## Data Source
&emsp;The source of the weather data comes from [Open-Meteo.com API](https://open-meteo.com).  It provides comprehensive data ,both historical and future forecasts, using over 30 weather models including NOAA.  The benefit of this open source API is that it allows for customizability and flexiblity in the specific data to be retrieved and included in the data model.  For example, more than 40 detailed hourly variables such as wind, precipitation, snow, etc can be included in the data to be retrieved from the API. 
## Pipeline Design
&emsp;The Weather Data Project uses a Medallion architecture consisting of three layers: **Bronze** → **Silver** → **Gold**.  The first Bronze layer is the initial raw ingestion of data from the source data's API resulting in a *JSON* file.  The second Silver layer results in the data being filtered, cleaned, and joined into a clean *CSV* table.  Finally, the Gold layer creates a business ready model for analytics optimized for dashboards and reporting.  The Gold layer output file will be a database *.db* file viewable on SQLite.        
&emsp;The benefit of this pipeline design is the organized and segmented steps as a result of the compartmentalization.  As the data moves up the layer, it increases in quality, reliability, and structure.  Each layer allows for easier debugging as any potential errors can be islolated and pinpointed faster.  Addtionally, keeping the raw, untouched data in the Bronze layer separate from the cleaned Silver layer allows for easier troubleshooting since the issue can be isolated to one layer.  As a result, the data is cleaned and and validated step by step in an organized and structured manner.  The structured separate layers also provides flexibility and scalability as processing due to changes in data size can be adjusted per layer.

## Pipeline Execution
**API ingestion** &rarr; **Data Cleaning** &rarr; **Parquet Output** &rarr; **SQL Loading** &rarr; **Logging** &rarr; **Config Files** &rarr; **Full Pipeline Orchestration**
#### 1. Prerequisites
* Install **GIT** for Windows = Allows connection with Github repos and its contents to fetch and retrieve files.
* Install **Requests** library by executing in terminal `pip install requests` =  Allows HTTP requests and interacting with web APIs.
* Install **Pandas** if needed by executing in terminal `pip install pandas`.
* Install **PyArrow** library by executing in terminal `pip install pyarrow` = Used for reading, writing various file formats (*CSV*, *JSON*, *Parquet*)
* Install **SQLite** for Windows =  Allows *.db* (database) file to be viewed & edited.
* Install **Logger** module in Python by executing in terminal `pip install logger` =  Allows to track events, diagnose errors, and monitor application behavior while a program runs. It serves as a structured, production-ready replacement for basic print() statements.

#### 2. Project Setup + Folder Structure

The core project folders on the local machine will be as follows:

WeatherDataProject  
 ┣ config  
 ┣ src  
 ┣ logs  
 ┣ data  
 &nbsp;&nbsp;&nbsp;┣ bronze  
 &nbsp;&nbsp;&nbsp;┣ silver  
 &nbsp;&nbsp;&nbsp;┗ gold   
 ┗ database  

<ins>Option 1: Use python script locally to easily create project folders</ins>  
a) First create the root project folder in the local machine; WeatherDataProject.  
b) Place the file *setup_project.py* in that folder.  
c) In command prompt, change directory to the project folder, then use that Python script to easily create the project folders by typing `python setup_project.py`.  
d) Manually download all the python script files in the *src* folder from the WeatherDataProject Github repository and place them in the *src* folder in the local machine.  

<ins>Option 2:  Clone WeatherDataProject folders & files from the Github repository</ins>  
a) In command prompt, type `git clone https://github.com/GrayFoxProductions/WeatherDataProject.git`


#### 3. Calling the Weather API + Error Handling  
First step in the Bronze layer is to extract raw data from the source API.  The script *fetch_weather.py* will connect to the API, handle any errors, parse *JSON*, and save the raw *JSON* file to the Bronze folder.  

<ins>Code content & function</ins>
- `requests.get()` = Python method for calling API's
- `try/except` = Catches any errors if any errors occur when connecting to the API
- `response.json()` = For parsing *JSON*
- Script also dynamically saves the *JSON* file dated
- Contains modular functions `fetch_weather()` & `save_to_bronze()` which will be utilized for pipeline orchestration below
   
:small_blue_diamond: To execute this step, run `python src/fetch_weather.py` in command prompt.
#### 4. Data Cleaning + Transformations  
The second step; Silver layer will transform the raw *JSON* data into a cleaned *CSV* table.

<p align="center">
  <em>Figure 1. Temperature Table Schema Layout</em><br>
  <img src="schema1.png">
</p>  

<ins>Code content & function</ins>  
- Lists & Dicts = Creating rows
- *JSON* Parsing = Reads UTF-8 *JSON* into a dictionary, validates required hourly keys (time and temperature_2m), maps optional hourly variables (falling back to None lists with warnings), converts timestamps via pd.to_datetime, attaches city, and enforces ordered_cols.
- Modular functions = `get_latest_bronze_file`, `clean_weather`, `save_to_silver`
- Error handling = `ValueError` if data is missing or incorrect
- File handling = reading *JSON*&rarr;writing *CSV* `to_csv`
- Paths & folders = `pathlib.Path` & `mkdir` creates Silver folder if it doesn't exist

:small_blue_diamond: In command prompt, run `python src/transform_weather.py` to execute this step.
#### 5. Converting *CSV* to Parquet  
:arrow_right: In command prompt, run `python src/load_to_sql.py`.  
#### 6. Loading Data into a SQL Database  
:small_blue_diamond: In command prompt, run `to_parquet.py`.  
<p align="center">
  <em>Figure 2. Temperature Database</em><br>
  <img src="schema2.png">
</p>

#### 7. Logging 
#### 8. Config Files 
#### 9. Pipeline Runner (mini DAG)  
:small_blue_diamond: In command prompt, run `python src/run_pipeline.py`.

## Project Reference


