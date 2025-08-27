# app.py

import string
import random
from flask import Flask, request, jsonify, redirect
from flask_sqlalchemy import SQLAlchemy
from urllib.parse import urlparse
from flask_cors import CORS # Import CORS
import os

# --- Initialization ---
app = Flask(__name__)
CORS(app) # Enable CORS for your entire app

# --- Database Configuration ---
# Get the absolute path of the project directory
basedir = os.path.abspath(os.path.dirname(__file__))
# Configure the SQLite database URI
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'url_shortener.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database connection
db = SQLAlchemy(app)

# --- Database Model ---
class URL(db.Model):
    """
    Represents a shortened URL in the database.
    """
    __tablename__ = 'urls'
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(), nullable=False)
    short_code = db.Column(db.String(12), unique=True, nullable=False) # Increased length for custom codes
    clicks = db.Column(db.Integer, default=0) # New field for tracking clicks

    def to_dict(self):
        """Helper to convert model instance to a dictionary."""
        return {
            'id': self.id,
            'original_url': self.original_url,
            'short_url': request.host_url + self.short_code,
            'clicks': self.clicks
        }

# --- Helper Functions ---
def generate_short_code(length=6):
    """
    Generates a unique alphanumeric short code of a given length.
    Handles collisions by checking the database.
    """
    characters = string.ascii_letters + string.digits
    while True:
        short_code = ''.join(random.choice(characters) for _ in range(length))
        if not URL.query.filter_by(short_code=short_code).first():
            return short_code

def is_valid_url(url):
    """
    Validates if the provided string is a well-formed URL.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

# --- API Endpoints ---
@app.route('/shorten', methods=['POST'])
def shorten_url():
    """
    Endpoint to create a new shortened URL.
    Expects a JSON payload with an 'url' key and an optional 'custom_code' key.
    """
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'URL is required in the request body.'}), 400

    original_url = data['url']
    if not is_valid_url(original_url):
        return jsonify({'error': 'Invalid URL provided.'}), 400

    custom_code = data.get('custom_code')
    
    if custom_code:
        # User wants a custom branded link
        if len(custom_code) > 12:
            return jsonify({'error': 'Custom code cannot exceed 12 characters.'}), 400
        if URL.query.filter_by(short_code=custom_code).first():
            return jsonify({'error': 'This custom code is already in use.'}), 409 # 409 Conflict
        short_code = custom_code
    else:
        # Generate a random short code
        short_code = generate_short_code()

    new_url = URL(original_url=original_url, short_code=short_code)
    
    try:
        db.session.add(new_url)
        db.session.commit()
        return jsonify(new_url.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create short URL. Please try again.'}), 500

@app.route('/<string:short_code>', methods=['GET'])
def redirect_to_url(short_code):
    """
    Endpoint to redirect a short URL to its original destination and count the click.
    """
    url_entry = URL.query.filter_by(short_code=short_code).first_or_404()
    
    try:
        # Increment the click count
        url_entry.clicks += 1
        db.session.commit()
        # Redirect to the original URL
        return redirect(url_entry.original_url, code=302)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'An error occurred during redirection.'}), 500

@app.route('/stats/<string:short_code>', methods=['GET'])
def get_stats(short_code):
    """
    Endpoint to get statistics for a shortened URL.
    """
    url_entry = URL.query.filter_by(short_code=short_code).first_or_404()
    return jsonify(url_entry.to_dict()), 200

# --- Main execution ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
