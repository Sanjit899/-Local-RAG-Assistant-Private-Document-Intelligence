from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

def create_app():
    """Application factory to initialize the Flask app."""
    app = Flask(__name__)
    CORS(app)  # Enables Cross-Origin Resource Sharing for the frontend

    # Configuration
    app.config['UPLOAD_FOLDER'] = 'data/uploads'
    app.config['MONGO_URI'] = os.getenv('MONGO_URI', 'mongodb://localhost:27017/rag_db')

    # Register Blueprints (we will create these later)
    from .routes import main_bp
    app.register_blueprint(main_bp)

    return app