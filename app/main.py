"""
BeamLab - Interactive Euler-Bernoulli Beam Vibration Analysis
Main application entry point.
"""

import dash
import dash_bootstrap_components as dbc
from dash import html
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    title="BeamLab - Beam Vibration Analysis"
)

# Import layout after app initialization
from app.layout import create_layout

app.layout = create_layout()

# Import callbacks after layout
import app.callbacks

if __name__ == '__main__':
    logger.info("Starting BeamLab application...")
    logger.info("Access the application at http://localhost:8050")
    app.run_server(debug=True, host='0.0.0.0', port=8050)
