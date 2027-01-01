
import os
from urllib.parse import quote_plus

from flask import Flask
from dotenv import load_dotenv

from models import db
from controllers.main_controller import main_bp
from controllers.db_controller import db_bp
from controllers.auth_controller import auth_bp
from controllers.dashboard_controller import dashboard_bp
from controllers.warden_controller import warden_bp
from controllers.resident_controller import resident_bp


# Project directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


# Load environment variables
load_dotenv(os.path.join(BASE_DIR, '.env'))


# Read MySQL configuration
MYSQL_USER = os.getenv('MYSQL_USER')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')
MYSQL_HOST = os.getenv('MYSQL_HOST')
MYSQL_PORT = os.getenv('MYSQL_PORT')
MYSQL_DB = os.getenv('MYSQL_DB')
SECRET_KEY = os.getenv('SECRET_KEY')


# Check configuration
required_values = [
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_DB,
    SECRET_KEY
]

if not all(required_values):
    raise ValueError("Please check your .env configuration.")


# Encode MySQL username and password
MYSQL_USER = quote_plus(MYSQL_USER)
MYSQL_PASSWORD = quote_plus(MYSQL_PASSWORD)


# Create MySQL database URI
DATABASE_URI = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
)


# Create Flask application
app = Flask(
    __name__,
    template_folder='templates',
    static_folder='static'
)


# Configure Flask
app.config['SECRET_KEY'] = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# Initialize database
db.init_app(app)


# Register Blueprints
app.register_blueprint(main_bp)
app.register_blueprint(db_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(warden_bp)
app.register_blueprint(resident_bp)


# Run application
if __name__ == '__main__':
    PORT = int(os.getenv('PORT', 5001))
    app.run(debug=True, port=PORT)
