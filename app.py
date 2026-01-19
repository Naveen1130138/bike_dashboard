import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------
# Page configuration
# -------------------------------
st.set_page_config(
    page_title="DC Bike Rentals Dashboard",
    layout="wide"
)

st.title("🚲 Washington D.C. Bike Rentals Dashboard")
st.markdown(
    """
    Interactive dashboard analyzing bike rental demand in Washington D.C.
    using weather, temporal, and working-day factors (2011–2012).
    """
)

# -------------------------------
# Load data
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("train.csv")

    # FIX: mixed datetime formats
    df["datetime"] = pd.to_datetime(
        df["datetime"],
        format="mixed",
        dayfirst=True
    )

    # Time features
    df["year"] = df["datetime"].dt.year
    df["month"] = df["datetime"].dt.month
    df["weekday"] = df["datetime"].dt.day_name()
    df["hour"] = df["datetime"].dt.hour

    # Season labels
    season_map = {
        1: "Spring",
        2: "Summer",
        3: "Fall",
        4: "Winter"
    }
    df["season"] = df["season"].map(season_map)

    # Day period
    df["day_period"] = pd.cut(
        df["hour"],
        bins=[0, 6, 12, 18, 24],
        labels=["Night", "Morning", "Afternoon", "Evening"],
        right=False
    )

    return df


df = load_data()

# -------------------------------
# Sidebar filters (interactive widgets)
# -------------------------------
st.sidebar.header("🔎 Filters")

year_filter = st.sidebar.multiselect(
    "Select Year(s)",
    options=sorted(df["year"].unique()),
    default=sorted(df["year"].unique())
)

season_filter = st.sidebar.multiselect(
    "Select Season(s)",
    options=df["season"].unique(),
    default=df["season"].unique()
)

workingday_filter = st.sidebar.selectbox(
    "Working Day",
    options=["All", "Working Day", "Non-Working Day"]
)

# Apply filters
filtered_df = df[
    (df["year"].isin(year_filter)) &
    (df["season"].isin(season_filter))
]

if workingday_filter == "Working Day":
    filtered_df = filtered_df[filtered_df["workingday"] == 1]
elif workingday_filter == "Non-Working Day":
    filtered_df = filtered_df[filtered_df["workingday"] == 0]

# -------------------------------
# KPI metrics
# -------------------------------
col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Rentals",
    f"{int(filtered_df['count'].sum()):,}"
)

col2.metric(
    "Average Hourly Rentals",
    f"{filtered_df['count'].mean():.1f}"
)

col3.metric(
    "Maximum Hourly Rentals",
    f"{filtered_df['count'].max():,}"
)

# -------------------------------
# Plot 1: Mean rentals by hour
# -------------------------------
st.subheader("⏰ Mean Hourly Rentals")

fig1, ax1 = plt.subplots()
hourly_mean = filtered_df.groupby("hour")["count"].mean()
ax1.plot(hourly_mean.index, hourly_mean.values)
ax1.set_xlabel("Hour of Day")
ax1.set_ylabel("Mean Rentals")
ax1.set_title("Mean Rentals by Hour of Day")
st.pyplot(fig1)

# -------------------------------
# Plot 2: Mean rentals by season
# -------------------------------
st.subheader("🍂 Mean Rentals by Season")

fig2, ax2 = plt.subplots()
season_mean = filtered_df.groupby("season")["count"].mean()
ax2.bar(season_mean.index, season_mean.values)
ax2.set_xlabel("Season")
ax2.set_ylabel("Mean Rentals")
ax2.set_title("Mean Rentals by Season")
st.pyplot(fig2)

# -------------------------------
# Plot 3: Working vs non-working days
# -------------------------------
st.subheader("🏢 Working vs Non-Working Days")

fig3, ax3 = plt.subplots()
wd_mean = filtered_df.groupby("workingday")["count"].mean()
ax3.bar(["Non-Working Day", "Working Day"], wd_mean.values)
ax3.set_ylabel("Mean Rentals")
ax3.set_title("Mean Rentals by Day Type")
st.pyplot(fig3)

# -------------------------------
# Plot 4: Mean rentals by weather
# -------------------------------
st.subheader("🌦️ Rentals by Weather Category")

fig4, ax4 = plt.subplots()
weather_mean = filtered_df.groupby("weather")["count"].mean()
ax4.bar(weather_mean.index.astype(str), weather_mean.values)
ax4.set_xlabel("Weather Category")
ax4.set_ylabel("Mean Rentals")
ax4.set_title("Mean Rentals by Weather")
st.pyplot(fig4)

# -------------------------------
# Plot 5: Day period vs working day
# -------------------------------
st.subheader("🕒 Rentals by Day Period and Working Day")

pivot = pd.pivot_table(
    filtered_df,
    values="count",
    index="day_period",
    columns="workingday",
    aggfunc="mean"
)

fig5, ax5 = plt.subplots()
pivot.plot(kind="bar", ax=ax5)
ax5.set_xlabel("Day Period")
ax5.set_ylabel("Mean Rentals")
ax5.set_title("Mean Rentals by Day Period")
ax5.legend(["Non-Working Day", "Working Day"])
st.pyplot(fig5)

# -------------------------------
# Footer
# -------------------------------
st.markdown("---")
st.markdown(
    "📊 **Data Source:** Kaggle – Bike Sharing Demand Dataset  \n"
    "🛠️ Dashboard built with Streamlit"
)
