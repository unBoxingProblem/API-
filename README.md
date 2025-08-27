# URL Shortener API with Flask & SQLite
A simple yet powerful RESTful API built with Python, Flask, and SQLite that provides a fast and efficient solution for shortening long URLs. This project includes features like custom-branded links and click tracking analytics, all accessible via API endpoints.

## Features
Shorten URLs: Convert any long URL into a short, manageable link.

Custom Branded Links: Users can suggest their own custom codes for vanity URLs (e.g., http://localhost:5000/my-event).

Click Tracking: Automatically counts every time a shortened link is used.

Link Analytics: An endpoint to retrieve statistics, including the total click count for any shortened URL.

Lightweight & Serverless: Uses SQLite for simple, file-based data persistence without needing a separate database server.

## Tech Stack
Backend: Python, Flask, Flask-SQLAlchemy, Flask-CORS

Database: SQLite

## Setup and Installation
Follow these steps to get the project running on your local machine.

1. Prerequisites
Python 3.x

pip (Python package installer)

2. Clone the Repository
If you're uploading to GitHub, a user would clone your repository like this:

git clone https://github.com/your-username/your-repository-name.git
cd your-repository-name

3. Set Up a Virtual Environment
It's highly recommended to use a virtual environment to manage project dependencies.

# Create a virtual environment
python3 -m venv venv

## Activate it
### On macOS/Linux:
source venv/bin/activate
### On Windows:
venv\Scripts\activate

4. Install Dependencies
Install all the required packages using the requirements.txt file.

pip install -r requirements.txt

5. Run the Application
Start the Flask development server. The first time you run it, it will automatically create the url_shortener.db database file in your project folder.

python app.py

The API will now be running and accessible at http://127.0.0.1:5000.

## API Endpoints Guide
You can interact with the API using any HTTP client like curl or Postman.

1. Shorten a URL
Endpoint: POST /shorten

Description: Creates a new short URL.

Request Body: A JSON object containing the url and an optional custom_code.

{
  "url": "https://www.your-long-url.com/with/a/very/long/path",
  "custom_code": "my-custom-link"
}

Example curl Request:

curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"url": "https://en.wikipedia.org/wiki/Flask_(web_framework)", "custom_code": "flask-wiki"}' \
  http://127.0.0.1:5000/shorten

Success Response (201 Created):

{
  "clicks": 0,
  "id": 1,
  "original_url": "https://en.wikipedia.org/wiki/Flask_(web_framework)",
  "short_url": "http://127.0.0.1:5000/flask-wiki"
}

2. Redirect a Short URL
Endpoint: GET /<short_code>

Description: Redirects to the original URL and increments the click counter.

Usage: Open the short URL directly in your web browser or use curl with the -L flag to follow the redirect.

Example: http://127.0.0.1:5000/flask-wiki

3. Get Link Statistics
Endpoint: GET /stats/<short_code>

Description: Retrieves the click count and other data for a specific short URL.

Example curl Request:

curl http://127.0.0.1:5000/stats/flask-wiki

Success Response (200 OK):

{
  "clicks": 1,
  "id": 1,
  "original_url": "https://en.wikipedia.org/wiki/Flask_(web_framework)",
  "short_url": "http://127.0.0.1:5000/flask-wiki"
}

