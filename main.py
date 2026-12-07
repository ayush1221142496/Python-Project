import os

from dash import Dash, html

dash_app = Dash(__name__)
dash_app.layout = html.Div(
    [
        html.H1("Welcome to python Dash"),
        html.P("My first Interactive Dashboard"),
        html.H2("Learning Dash Framework"),
    ]
)

# Expose the underlying Flask WSGI application as `app` for Vercel / Gunicorn.
app = dash_app.server

if __name__ == "__main__":
    dash_app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8050")),
    )
