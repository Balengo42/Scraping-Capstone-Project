import sqlite3
import pandas as pd

TEMP = "Temperature (℉)"
WIND = "Wind Speed (mph)"

raw = pd.read_csv("raw_weather.csv")
print("Rows:", len(raw))

clean = raw.copy()
clean = clean.rename(columns={"Condtition": "Condition"})
clean[TEMP] = pd.to_numeric(clean[TEMP].str.replace(" °F", "", regex=False), errors="coerce")
clean[WIND] = pd.to_numeric(clean[WIND].str.replace(" mph", "", regex=False), errors="coerce")
clean["Wind Direction"] = clean["Wind Direction"].str.replace("From ", "", regex=False)
clean = clean.dropna(subset=["City", TEMP])
clean = clean.drop_duplicates(subset=["City", "Country"])
print("Rows:", len(clean))


average = clean[TEMP].mean()
comparison = clean[["City", "Country", TEMP]].copy()
comparison["Difference From Average"] = (comparison[TEMP] - average).round(1)
comparison["Above or Below"] = "Below"
comparison.loc[comparison[TEMP] > average, "Above or Below"] = "Above"
comparison["Far From Average"] = "No"
comparison.loc[comparison[TEMP] >= average * 1.5, "Far From Average"] = "Far above"
comparison.loc[comparison[TEMP] <= average / 1.5, "Far From Average"] = "Far below"
clean.to_csv("clean_weather.csv", index=False)
comparison.to_csv("temperature_comparison.csv", index=False)

files = {
    "raw_weather": "raw_weather.csv",
    "clean_weather": "clean_weather.csv",
    "temperature_comparison": "temperature_comparison.csv",}

with sqlite3.connect("weather.db") as conn:
    for table, file in files.items(): 
        pd.read_csv(file).to_sql(table, conn, if_exists="replace", index=False)

    query = """
    SELECT "Far From Average", COUNT(*) AS cities
    FROM temperature_comparison
    GROUP BY "Far From Average";
    """
    print(pd.read_sql(query, conn))

conn.close()
