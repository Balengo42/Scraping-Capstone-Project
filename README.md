# Scraping-Capstone-Project

## What it does
In this project, I scrape from the site timeanddate.com/weather for North America with Selenium,save the raw CSV, and clean
with pandas.

## Setup
1. Clone the repo 
2. python -m venv .venv, then activate it
3. pip install -r requirements.txt
4. Run python scrapingcode.py

## Output files 
- raw_weather.csv: raw scraped data 
- clean_weather.csv: cleaned data

# Data cleaning steps 
- Renamed the temperature and wind speed columns to include their units
- Removed the °F and mph text from the values
- Converted temperature / wind speed from text to numbers
- Removed the "From " from wind direction
- Dropped rows with no city name

## Dashboard
![Dashboard screenshot](dashboard.png)

streamlit_app.py reads weather.db and shows three Plotly charts: average temperature by country, wind speed vs. temperature, and how many cities are far from the average. The sidebar filters by country, above or below the average, and minimum temperature.