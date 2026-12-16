import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px


query = """
SELECT c.City,
       c.Country,
       c."Temperature (℉)" AS Temperature,
       c."Wind Speed (mph)" AS "Wind Speed",
       t."Difference From Average" AS "Difference From Average",
       t."Above or Below" AS "Above or Below",
       t."Far From Average" AS "Far From Average"
FROM clean_weather AS c
JOIN temperature_comparison AS t
  ON c.City = t.City AND c.Country = t.Country;
"""
with sqlite3.connect("weather.db") as conn:
    df = pd.read_sql(query, conn)


st.title("North America Temperatures and Weather")
st.write("Use the filters in the sidebar to explore the cities. A city is far above or far below "
         "when it is 1.5 times above or below the average temperature of all cities.")


st.sidebar.header("Filter Options")
countries = ["All"] + sorted(df["Country"].unique())
selected_country = st.sidebar.selectbox("Select Country", countries)
selected_side = st.sidebar.selectbox("Above or Below Average", ["All", "Above", "Below"])
min_temp = st.sidebar.slider("Minimum Temperature (℉)", int(df["Temperature"].min()), int(df["Temperature"].max()), int(df["Temperature"].min()))


filtered_df = df[df["Temperature"] >= min_temp]
if selected_country != "All":
    filtered_df = filtered_df[filtered_df["Country"] == selected_country]
if selected_side != "All":
    filtered_df = filtered_df[filtered_df["Above or Below"] == selected_side]


col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Cities", len(filtered_df))
with col2:
    st.metric("Average Temperature", f"{filtered_df['Temperature'].mean():.1f} ℉")
with col3:
    st.metric("Average of All Cities", f"{df['Temperature'].mean():.1f} ℉")

st.subheader("Average Temperature by Country")
by_country = filtered_df.groupby("Country")["Temperature"].mean().reset_index()
bar_chart = px.bar(by_country, x="Country", y="Temperature")
st.plotly_chart(bar_chart)


st.subheader("Wind Speed and Temperature")
scatter_chart = px.scatter(filtered_df, x="Temperature", y="Wind Speed",
                           color="Far From Average", hover_data=["City"])
st.plotly_chart(scatter_chart)

st.subheader("Cities Far From the Average")
counts = filtered_df.groupby("Far From Average")["City"].count().reset_index()
counts = counts.rename(columns={"City": "Number of Cities"})
count_chart = px.bar(counts, x="Far From Average", y="Number of Cities")
st.plotly_chart(count_chart)

st.subheader("Cities Above or Below the Average")
st.write(filtered_df)