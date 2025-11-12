"""
BeamLab - Interactive Euler-Bernoulli Beam Vibration Analysis
Main application entry point.
"""

import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Import app instance
from app_instance import app

# Import layout and callbacks
from layout import create_layout
import callbacks

# Set layout
app.layout = create_layout()

if __name__ == '__main__':
    logger.info("Starting BeamLab application...")
    logger.info("Access the application at http://localhost:8050")
    logger.info(f"Callbacks registered: {len(app.callback_map)}")
    app.run_server(debug=True, host='0.0.0.0', port=8050, use_reloader=False)
