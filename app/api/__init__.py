from flask import Blueprint, jsonify

# Create the Blueprint
api = Blueprint('api', __name__, url_prefix='/api/v1')

# Health check endpoint
@api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

# Import routes after Blueprint is created to avoid circular imports
from .routes import *  # This will import all routes from routes.py