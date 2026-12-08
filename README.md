# Airbnb Data Analysis Dashboard

Interactive Airbnb Data Analysis Dashboard built with Python, Dash, Plotly, and Pandas, configured for local execution and Vercel deployment.

## Features

- **Dynamic KPI Summary Cards**: Displays `Total Listings`, `Average Price`, and `Average Minimum Nights`, updating live as filters change.
- **Interactive Filters**:
  - **Room Type Dropdown**: Filter by `All Rooms`, `Entire home/apt`, `Private room`, or `Shared room`.
  - **Synchronized Maximum Price Slider & Numeric Input**: Adjust the price ceiling via slider or direct numeric entry.
- **Visualizations**:
  - **Airbnb Price Distribution**: Interactive histogram of listing prices.
  - **Listings by Room Type**: Pie chart breakdown of room categories.
  - **Airbnb Listings Location**: Interactive map colored by price (`Plasma` scale) with hover details for each listing.

## Setup & Run Locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:8050` in your browser.
