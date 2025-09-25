Empowerverse Video Recommendation Engine
This project is a sophisticated backend recommendation system built for the Empowerverse platform. It leverages a deep learning model to provide personalized video content suggestions to users based on their engagement patterns and the semantic content of the videos.
The system is built as a robust FastAPI application, designed for performance, scalability, and ease of use.

Key Features:

Personalized Recommendations: Delivers a unique content feed for each user based on their interaction history (likes, views).
Deep Learning Content Analysis: Utilizes a Sentence-Transformer neural network (all-MiniLM-L6-v2) to understand the semantic meaning of video titles and descriptions, enabling highly relevant, content-based recommendations.
Handles Cold Start Problem: For new users with no interaction history, the system intelligently falls back to recommending the most popular content, ensuring a good user experience from the very first visit.
Category-Specific Filtering: Allows users to receive personalized recommendations within a specific category (e.g., "motivation", "love").
RESTful API: Exposes a clean, simple, and well-documented API for front-end applications to consume.
Automated API Documentation: Generates interactive API documentation automatically using FastAPI's native support for OpenAPI and Swagger UI.
Important Note on Data Source
During development, the provided Flic-Token for the external data collection API was found to be inactive, consistently returning a 401 Unauthorized error.
To ensure a fully demonstrable and testable solution, a mock data provider was implemented in app/data_collector.py. This script generates a realistic set of users, videos, and interaction histories, allowing the core recommendation logic and all API functionalities to be thoroughly tested and validated. This workaround demonstrates the system's capabilities in the absence of a live data source.
Technology Stack

Backend Framework: FastAPI
Database: SQLite with SQLAlchemy ORM
Database Migrations: Alembic
AI / Deep Learning: Sentence-Transformers (PyTorch)
Data Validation: Pydantic
API Server: Uvicorn
Getting Started
Follow these instructions to set up and run the project locally.

1. Prerequisites
Python 3.10+
A Python virtual environment tool (venv)


2. Installation & Setup
Clone the repository:
git clone <your-repository-url>
cd video-recommendation-assignmnt


Create and activate a virtual environment:
# Create the environment
python -m venv venv

# Activate on Windows (PowerShell/cmd)
venv\Scripts\activate

# Activate on macOS/Linux (bash)
source venv/bin/activate


Install the required dependencies:
pip install -r requirements.txt


3. Database Setup
The project uses Alembic to manage database schemas. Run the following command to create your local recommendations.db file and set up all the necessary tables.
alembic upgrade head


Running the Application
Once the setup is complete, you can start the FastAPI server with this command:
uvicorn app.main:app --reload


The server will start up. Because it is using the mock data provider, the startup process will be very fast. You will see logs indicating that the AI model has been loaded and the mock data has been generated and stored.
The API will be available at http://127.0.0.1:8000.
How to Use / API Endpoints
The best way to test the API is through the interactive Swagger documentation.
Make sure the server is running.
Open your web browser and navigate to http://127.0.0.1:8000/docs.
GET /feed
This is the primary endpoint for fetching recommendations.
Parameters:
username (string, required): The username of the user to get recommendations for.
project_code (string, optional): A category code to filter the recommendations.
Example Test Cases (using the built-in mock data):
Get personalized recommendations for "alpha":
[http://127.0.0.1:8000/feed?username=alpha](http://127.0.0.1:8000/feed?username=alpha)

Expected Result: A list of "motivation" videos that alpha has not seen yet.
Get personalized recommendations for "beta":
[http://127.0.0.1:8000/feed?username=beta](http://127.0.0.1:8000/feed?username=beta)

Expected Result: A list of "love" themed videos that beta has not seen yet.
Get filtered recommendations for "gamma":
[http://127.0.0.1:8000/feed?username=gamma&project_code=comedy](http://127.0.0.1:8000/feed?username=gamma&project_code=comedy)


