"""Interactive Airbnb Data Analysis Dashboard built with Dash and Plotly."""

import os
from pathlib import Path

from dash import Dash, Input, Output, State, ctx, dcc, html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from generate_data import build_listings_rows

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "airbnb_listings.csv"
ASSETS_DIR = BASE_DIR / "assets"
MAP_MAX_POINTS = 5000

ROOM_COLOR_MAP = {
    "Private room": "#636EFA",
    "Entire home/apt": "#EF553B",
    "Shared room": "#00CC96",
    "Hotel room": "#AB63FA",
}


def load_data(csv_path: Path = DATA_PATH) -> pd.DataFrame:
    """Load Airbnb listings from CSV, falling back to deterministic in-memory generation."""
    if csv_path.exists():
        return pd.read_csv(csv_path)
    return pd.DataFrame(build_listings_rows())


df_listings = load_data()
MIN_PRICE = int(df_listings["price"].min())
MAX_PRICE = int(df_listings["price"].max())
ROOM_OPTIONS = [{"label": "All Rooms", "value": "ALL"}] + [
    {"label": rt, "value": rt}
    for rt in sorted(df_listings["room_type"].unique())
]


def filter_listings(room_type: str | None, max_price: int | float | None) -> pd.DataFrame:
    """Filter listings by selected room type and maximum price."""
    price_cap = MAX_PRICE if max_price is None else float(max_price)
    filtered = df_listings[df_listings["price"] <= price_cap]
    if room_type and room_type != "ALL":
        filtered = filtered[filtered["room_type"] == room_type]
    return filtered


def build_price_histogram(filtered: pd.DataFrame) -> go.Figure:
    """Build the Airbnb Price Distribution histogram."""
    if filtered.empty:
        fig = go.Figure()
        fig.update_layout(
            title="Airbnb Price Distribution",
            xaxis_title="price",
            yaxis_title="count",
            annotations=[{"text": "No listings match filters", "showarrow": False}],
        )
        return fig

    fig = px.histogram(
        filtered,
        x="price",
        nbins=30,
        title="Airbnb Price Distribution",
        color_discrete_sequence=["#636EFA"],
    )
    fig.update_layout(
        template="plotly",
        margin={"l": 50, "r": 20, "t": 50, "b": 45},
        xaxis_title="price",
        yaxis_title="count",
        bargap=0.02,
    )
    return fig


def build_room_type_pie(filtered: pd.DataFrame) -> go.Figure:
    """Build the Listings by Room Type pie chart."""
    if filtered.empty:
        fig = go.Figure()
        fig.update_layout(
            title="Listings by Room Type",
            annotations=[{"text": "No listings match filters", "showarrow": False}],
        )
        return fig

    counts = (
        filtered["room_type"]
        .value_counts()
        .rename_axis("room_type")
        .reset_index(name="count")
    )
    fig = px.pie(
        counts,
        names="room_type",
        values="count",
        title="Listings by Room Type",
        color="room_type",
        color_discrete_map=ROOM_COLOR_MAP,
    )
    fig.update_traces(textposition="inside", textinfo="percent")
    fig.update_layout(
        template="plotly",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
        legend={"orientation": "v", "yanchor": "top", "y": 1.0, "x": 1.02},
    )
    return fig


def build_listings_map(filtered: pd.DataFrame) -> go.Figure:
    """Build the interactive geographic scatter map colored by price."""
    if filtered.empty:
        fig = go.Figure()
        fig.update_layout(
            title="Airbnb Listings Location",
            annotations=[{"text": "No listings match filters", "showarrow": False}],
        )
        return fig

    plot_df = (
        filtered.sample(n=MAP_MAX_POINTS, random_state=42)
        if len(filtered) > MAP_MAX_POINTS
        else filtered
    )
    center_lat = float(plot_df["latitude"].mean())
    center_lon = float(plot_df["longitude"].mean())

    common_kwargs = {
        "data_frame": plot_df,
        "lat": "latitude",
        "lon": "longitude",
        "color": "price",
        "color_continuous_scale": "Plasma",
        "range_color": [MIN_PRICE, MAX_PRICE],
        "hover_name": "name",
        "hover_data": {
            "neighbourhood_group": True,
            "neighbourhood": True,
            "room_type": True,
            "price": ":$,",
            "minimum_nights": True,
            "latitude": False,
            "longitude": False,
        },
        "title": "Airbnb Listings Location",
        "zoom": 10.2,
        "center": {"lat": center_lat, "lon": center_lon},
        "height": 480,
    }

    if hasattr(px, "scatter_map"):
        fig = px.scatter_map(**common_kwargs, map_style="carto-positron")
    else:
        fig = px.scatter_mapbox(**common_kwargs, mapbox_style="carto-positron")

    fig.update_traces(marker={"size": 6, "opacity": 0.72})
    fig.update_layout(
        margin={"l": 10, "r": 20, "t": 50, "b": 10},
        coloraxis_colorbar={"title": "price"},
    )
    return fig


dash_app = Dash(
    __name__,
    assets_folder=str(ASSETS_DIR),
    title="Airbnb Data Analysis Dashboard",
)
# Expose Flask WSGI app as `app` for Vercel / Gunicorn.
app = dash_app.server

dash_app.layout = html.Div(
    className="dashboard-container",
    children=[
        html.H1("Airbnb Data Analysis Dashboard", className="dashboard-title"),
        html.Hr(className="section-divider"),
        html.Div(
            className="kpi-row",
            children=[
                html.Div(
                    className="kpi-card",
                    children=[
                        html.Div("Total Listings", className="kpi-label"),
                        html.Div(
                            f"{len(df_listings):,}",
                            id="kpi-total-listings",
                            className="kpi-value",
                        ),
                    ],
                ),
                html.Div(
                    className="kpi-card",
                    children=[
                        html.Div("Average Price", className="kpi-label"),
                        html.Div(
                            f"${df_listings['price'].mean():,.2f}",
                            id="kpi-avg-price",
                            className="kpi-value",
                        ),
                    ],
                ),
                html.Div(
                    className="kpi-card",
                    children=[
                        html.Div("Average Minimum Nights", className="kpi-label"),
                        html.Div(
                            f"{df_listings['minimum_nights'].mean():.1f}",
                            id="kpi-avg-min-nights",
                            className="kpi-value",
                        ),
                    ],
                ),
            ],
        ),
        html.Hr(className="section-divider"),
        html.Div(
            className="controls-section",
            children=[
                html.Div(
                    className="control-group",
                    children=[
                        html.Label("Select Room Type", className="control-label"),
                        dcc.Dropdown(
                            id="room-type-dropdown",
                            options=ROOM_OPTIONS,
                            value="ALL",
                            clearable=False,
                            className="room-dropdown",
                        ),
                    ],
                ),
                html.Div(
                    className="control-group",
                    children=[
                        html.Label("Select Maximum Price", className="control-label"),
                        html.Div(
                            className="slider-row",
                            children=[
                                html.Div(
                                    className="slider-wrapper",
                                    children=[
                                        dcc.Slider(
                                            id="max-price-slider",
                                            min=MIN_PRICE,
                                            max=MAX_PRICE,
                                            step=1,
                                            value=MAX_PRICE,
                                            marks=None,
                                            tooltip={
                                                "placement": "bottom",
                                                "always_visible": True,
                                            },
                                        )
                                    ],
                                ),
                                dcc.Input(
                                    id="max-price-input",
                                    type="number",
                                    min=MIN_PRICE,
                                    max=MAX_PRICE,
                                    step=1,
                                    value=MAX_PRICE,
                                    debounce=False,
                                    className="price-number-input",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            className="charts-top-row",
            children=[
                html.Div(
                    className="chart-half",
                    children=[
                        dcc.Graph(
                            id="price-histogram",
                            figure=build_price_histogram(df_listings),
                            config={"displayModeBar": True},
                        )
                    ],
                ),
                html.Div(
                    className="chart-half",
                    children=[
                        dcc.Graph(
                            id="room-type-pie",
                            figure=build_room_type_pie(df_listings),
                            config={"displayModeBar": True},
                        )
                    ],
                ),
            ],
        ),
        html.Div(
            className="chart-full",
            children=[
                dcc.Graph(
                    id="listings-map",
                    figure=build_listings_map(df_listings),
                    config={"scrollZoom": True, "displayModeBar": True},
                )
            ],
        ),
    ],
)


@dash_app.callback(
    Output("max-price-slider", "value"),
    Output("max-price-input", "value"),
    Input("max-price-slider", "value"),
    Input("max-price-input", "value"),
    State("max-price-slider", "value"),
)
def sync_price_controls(slider_val, input_val, current_slider):
    """Keep the maximum price slider and numeric input synchronized."""
    trigger = ctx.triggered_id
    if trigger == "max-price-input":
        if input_val is None:
            return current_slider, current_slider
        clamped = max(MIN_PRICE, min(MAX_PRICE, int(input_val)))
        return clamped, clamped
    if trigger == "max-price-slider":
        clamped = max(MIN_PRICE, min(MAX_PRICE, int(slider_val)))
        return clamped, clamped
    return MAX_PRICE, MAX_PRICE


@dash_app.callback(
    Output("kpi-total-listings", "children"),
    Output("kpi-avg-price", "children"),
    Output("kpi-avg-min-nights", "children"),
    Output("price-histogram", "figure"),
    Output("room-type-pie", "figure"),
    Output("listings-map", "figure"),
    Input("room-type-dropdown", "value"),
    Input("max-price-slider", "value"),
)
def update_dashboard(room_type, max_price):
    """Update KPIs and all three charts when filters change."""
    filtered = filter_listings(room_type, max_price)

    total_count = len(filtered)
    if total_count == 0:
        avg_price_str = "$0.00"
        avg_nights_str = "0.0"
    else:
        avg_price_str = f"${filtered['price'].mean():,.2f}"
        avg_nights_str = f"{filtered['minimum_nights'].mean():.1f}"

    return (
        f"{total_count:,}",
        avg_price_str,
        avg_nights_str,
        build_price_histogram(filtered),
        build_room_type_pie(filtered),
        build_listings_map(filtered),
    )


if __name__ == "__main__":
    dash_app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8050")),
    )
