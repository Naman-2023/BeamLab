"""
Dash app instance - separate file to avoid circular imports.
"""

import dash
import dash_bootstrap_components as dbc

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    title="BeamLab - Beam Vibration Analysis"
)

server = app.server
