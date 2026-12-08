from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import pandas as pd
driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
driver.get("https://www.timeanddate.com/weather/?continent=namerica")
results= []

body = driver.find_element(By.CSS_SELECTOR, 'body')
first_city= body.find_element(By.CSS_SELECTOR, 'td[class="tad-weather-table__city-cell"]')
parent_div= first_city.find_element(By.XPATH, '../..')
all_cities= parent_div.find_elements(By.CSS_SELECTOR, 'tr')

for cities in all_cities:
    dict1={}
    try:
        city_locator= cities.find_element(By.CSS_SELECTOR,'td[class="tad-weather-table__city-cell"]')
        city= city_locator.text
        dict1["City"]= city

        country_locator= cities.find_element(By.CSS_SELECTOR, 'td[class="tad-weather-table__country-cell"]')
        country= country_locator.text
        dict1["Country"]= country

        condition_locator= cities.find_element(By.CSS_SELECTOR, 'div[class="tad-weather-table__tooltip-wrapper"]')
        conditon= condition_locator.get_attribute('data-tooltip')
        dict1["Condtition"]= conditon

        temp_locator= cities.find_element(By.CSS_SELECTOR, 'td[class="tad-weather-table__temperature-cell"]' )
        temp = temp_locator.text
        dict1["Temperature (℉)"]= temp

        wind_locator = cities.find_element(By.CSS_SELECTOR, 'div[class="tad-weather-table__wind-cell-inner"]')
        wind = wind_locator.text
        dict1["Wind Speed (mph)"]= wind

        wind_direction_locator= cities.find_element(By.CSS_SELECTOR, 'td[class="tad-weather-table__wind-cell"]')
        wind_direction= wind_direction_locator.find_element(By.CSS_SELECTOR, 'svg title')
        direction= wind_direction.get_attribute('textContent')
        dict1["Wind Direction"]= direction

        time_locator = cities.find_element(By.CSS_SELECTOR, 'span[class="tad-weather-table__row-time-value"]')
        time= time_locator.text 
        dict1["Time"]= time


        results.append(dict1)

    except NoSuchElementException: 
        dict1["Time"]= None
        dict1["Wind Direction"]= None
        dict1["Condtition"]= None
        dict1["Temperature (℉)"]= None
        dict1["Wind Speed (mph)"]= None

dataframe= pd.DataFrame(results)
dataframe.to_csv('raw_weather.csv', index= False)

# Cleaning dataframe 
dataframe.info()

new_dataframe= dataframe
new_dataframe["Temperature (℉)"]= new_dataframe['Temperature (℉)'].str.replace(" °F","",regex=False)
new_dataframe["Wind Speed (mph)"]= new_dataframe['Wind Speed (mph)'].str.replace(" mph","",regex=False)
new_dataframe["Temperature (℉)"] = pd.to_numeric(new_dataframe["Temperature (℉)"], errors="coerce")
new_dataframe["Wind Speed (mph)"] = pd.to_numeric(new_dataframe["Wind Speed (mph)"], errors="coerce")
new_dataframe["Wind Direction"]= new_dataframe['Wind Direction'].str.replace("From ","",regex=False)
new_dataframe = new_dataframe.dropna(subset=["City"])

new_dataframe.to_csv('clean_weather.csv', index=False)

import sqlite3

with sqlite3.connect("weather.db") as conn:
    new_dataframe.to_sql("clean_weather", conn, if_exists="replace", index=False)