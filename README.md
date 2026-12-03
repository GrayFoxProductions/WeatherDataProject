# Weather Data Project
This is an open source data engineering project that uses a simple and clean data pipeline.  
The project uses a Bronze → Silver → Gold architecture and includes:

- API ingestion  
- Data cleaning  
- Parquet output  
- SQL loading  
- Logging  
- Config files  
- Full pipeline orchestration

The folder on the local machine will be as follows:

WeatherDataProject  
 ┣ config  
 ┣ src  
 ┣ logs  
 ┣ data  
 ┃&nbsp;&nbsp;┣ bronze  
 ┃&nbsp;&nbsp;┣ silver  
 ┃&nbsp;&nbsp;┗ gold   
 ┣ database  
 ┗ README.md



## Steps that are done: 

1: Project Setup + Folder Structure  
2: Calling the Weather API + Error Handling  
3: Data Cleaning + Transformations  
4: Converting *CSV* to Parquet  
5: Loading Data into a SQL Database  
6: Logging (the thing engineers use daily)  
7: Config Files (your future best friend)  
8: Pipeline Runner (mini Aiflow DAG)  
Conclusion: Future dashboards + final thoughts


### Prerequisites
* Install **GIT** for Windows = Allows connection with Github repos and its contents to fetch and retrieve files.
* Install **Requests** library by executing in terminal *pip install requests* =  Allows HTTP requests and interacting with web APIs.
* Install **Pandas** if needed by executing in terminal *pip install pandas*.
* Install **SQLite** for Windows =  Allows *.db* (database) file to be viewed & edited.
* Install **Logger** module in Python by executing in terminal *pip install logger* =  Allows to track events, diagnose errors, and monitor application behavior while a program runs. It serves as a structured, production-ready replacement for basic print() statements.
  
