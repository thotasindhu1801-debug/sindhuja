import pandas as pd
from dash import Dash, dcc, html
import plotly.express as px
from datetime import datetime
import pytz

# ---------------------------
# Load Dataset
# ---------------------------
df = pd.read_csv("Play Store Data.csv")

# ---------------------------
# Data Cleaning
# ---------------------------

# Remove null values
df = df.dropna(subset=["Category", "Rating", "Reviews", "Installs", "Size", "Last Updated"])

# Convert Reviews
df["Reviews"] = pd.to_numeric(df["Reviews"], errors="coerce")

# Convert Rating
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

# Convert Installs
df["Installs"] = (
    df["Installs"]
    .astype(str)
    .str.replace(",", "")
    .str.replace("+", "", regex=False)
)

df["Installs"] = pd.to_numeric(df["Installs"], errors="coerce")

# Convert Size into MB
def convert_size(size):
    if pd.isna(size):
        return None

    size = str(size)

    if size.endswith("M"):
        return float(size[:-1])

    elif size.endswith("k"):
        return float(size[:-1]) / 1024

    else:
        return None

df["Size_MB"] = df["Size"].apply(convert_size)

# Last Updated
df["Last Updated"] = pd.to_datetime(df["Last Updated"], errors="coerce")

# ---------------------------
# Apply Filters
# ---------------------------

filtered = df[
    (df["Rating"] >= 4.0) &
    (df["Size_MB"] < 10) &
    (df["Last Updated"].dt.month == 1)
]

# ---------------------------
# Top 10 Categories by Installs
# ---------------------------

top_categories = (
    filtered.groupby("Category")["Installs"]
    .sum()
    .nlargest(10)
    .index
)

filtered = filtered[filtered["Category"].isin(top_categories)]

# ---------------------------
# Summary Data
# ---------------------------

summary = (
    filtered.groupby("Category")
    .agg(
        Average_Rating=("Rating", "mean"),
        Total_Reviews=("Reviews", "sum")
    )
    .reset_index()
)

# Convert to long format
plot_df = summary.melt(
    id_vars="Category",
    value_vars=["Average_Rating", "Total_Reviews"],
    var_name="Metric",
    value_name="Value"
)

# ---------------------------
# Create Chart
# ---------------------------

fig = px.bar(
    plot_df,
    x="Category",
    y="Value",
    color="Metric",
    barmode="group",
    title="Average Rating vs Total Reviews (Top 10 Categories)"
)

# ---------------------------
# Time Condition (3 PM–5 PM IST)
# ---------------------------

ist = pytz.timezone("Asia/Kolkata")
current_time = datetime.now(ist).time()

start = datetime.strptime("15:00", "%H:%M").time()
end = datetime.strptime("17:00", "%H:%M").time()

app = Dash(__name__)

if start <= current_time < end:

    app.layout = html.Div([
        html.H2("Google Play Store Dashboard"),
        dcc.Graph(figure=fig)
    ])

else:

    app.layout = html.Div([
        html.H1(
            "Chart is available only between 3:00 PM and 5:00 PM IST.",
            style={"textAlign": "center", "color": "red"}
        )
    ])

# ---------------------------
# Run App
# ---------------------------

if __name__ == "__main__":
    app.run(debug=True)