"""
SimpleTimeService - A minimal web service that returns current timestamp and visitor IP

This microservice provides a single endpoint that returns:
- Current server timestamp in ISO 8601 format
- IP address of the requesting client
"""

from flask import Flask, jsonify, request
from datetime import datetime
import logging
import os

# Initialize Flask app
app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.route('/', methods=['GET'])
def get_time_and_ip():
    """
    Returns current timestamp and visitor's IP address as JSON
    
    Returns:
        JSON response with structure:
        {
            "timestamp": "<current ISO 8601 timestamp>",
            "ip": "<visitor IP address>"
        }
    """
    try:
        # Get current timestamp in ISO 8601 format
        current_time = datetime.now().isoformat()
        
        # Get visitor's IP address
        # Check for X-Forwarded-For header (for proxies/load balancers)
        if request.headers.get('X-Forwarded-For'):
            visitor_ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request.headers.get('X-Real-IP'):
            visitor_ip = request.headers.get('X-Real-IP')
        else:
            visitor_ip = request.remote_addr
        
        # Prepare response
        response_data = {
            "timestamp": current_time,
            "ip": visitor_ip
        }
        
        logger.info(f"Request from {visitor_ip} at {current_time}")
        
        return jsonify(response_data), 200
    
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for Kubernetes liveness/readiness probes
    
    Returns:
        JSON response indicating service health
    """
    return jsonify({"status": "healthy"}), 200


if __name__ == '__main__':
    # Get port from environment variable or default to 8080
    port = int(os.environ.get('PORT', 8080))
    
    logger.info(f"Starting SimpleTimeService on port {port}")
    
    # Run the Flask app
    # In production, this should be run with a proper WSGI server like gunicorn
    app.run(host='0.0.0.0', port=port, debug=False)
