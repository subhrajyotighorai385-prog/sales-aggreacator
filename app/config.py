import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))
project_root = os.path.abspath(os.path.join(basedir, '..'))

class Config:
    """Base application configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sales-nexus-dev-secret-key-2025-btech-cse-aiml')
    
    # Database
    db_path = os.path.join(project_root, 'sales_nexus.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{db_path}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload and Report directories
    UPLOAD_FOLDER = os.path.join(project_root, 'uploads')
    REPORTS_FOLDER = os.path.join(project_root, 'reports')
    SAMPLE_DATA_FOLDER = os.path.join(project_root, 'data', 'sample_data')
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 32 MB max file size
    
    # AI / LLM Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'local')
    
    # High-Value Sales Threshold default ($ or INR)
    DEFAULT_PREMIUM_THRESHOLD = 500.00

# Ensure essential runtime directories exist
for folder in [Config.UPLOAD_FOLDER, Config.REPORTS_FOLDER, Config.SAMPLE_DATA_FOLDER]:
    os.makedirs(folder, exist_ok=True)
