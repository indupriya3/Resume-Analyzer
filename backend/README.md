# AI Resume Analyzer Backend

This is the backend for the Smart Resume Job Matcher project. It provides RESTful API endpoints for analyzing resumes, matching jobs, and storing analysis results using FastAPI and MongoDB.

## Features

- **Resume Analysis:** Upload PDF, DOCX, DOC, or TXT resumes for parsing and skill extraction.
- **Job Matching:** Matches parsed resumes to jobs in the database and provides upskilling suggestions.
- **History:** Stores and retrieves analysis history.
- **Health & Status:** Health check and status endpoints for monitoring.

## Requirements

- Python 3.8+
- MongoDB (local or remote)
- All dependencies in `requirements.txt`
- spaCy English model (`en_core_web_sm`)

## Setup

1. **Clone the repository and navigate to the backend folder:**
   ```sh
   cd backend
   ```

2. **Create a virtual environment (optional but recommended):**
   ```sh
   python -m venv venv
   venv\Scripts\activate   # On Windows
   ```

3. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   ```

4. **Install the spaCy English model:**
   ```sh
   python -m spacy download en_core_web_sm
   ```

5. **Configure environment variables:**
   - Edit `.env` file with your MongoDB connection string and database name:
     ```
     MONGO_URL="mongodb://localhost:27017"
     DB_NAME="test_database"
     ```

6. **Start MongoDB** (if running locally).

7. **Run the backend server:**
   ```sh
   uvicorn server:app --reload --port 8001
   ```

## API Endpoints

- `GET /api/`  
  API root. Returns status message.

- `GET /api/health`  
  Health check endpoint.

- `POST /api/analyze-resume`  
  Upload a resume file for analysis.  
  **Body:** `multipart/form-data` with a `file` field.

- `GET /api/jobs`  
  Get all available jobs in the database.

- `GET /api/analysis-history?limit=10`  
  Get recent resume analysis history.

- `POST /api/status`  
  Create a status check.

- `GET /api/status`  
  Get all status checks.

## Notes

- Make sure the `resume_parser.py` file exists and implements the `ResumeParser` and `JobMatcher` classes.
- CORS is enabled for all origins by default. Adjust in `server.py` if needed.
- The backend is designed to work with the React frontend in the main project.

## Troubleshooting

- **spaCy model not found:**  
  Run `python -m spacy download en_core_web_sm`
- **MongoDB connection errors:**  
  Ensure MongoDB is running and your `.env` is correct.
- **Method Not Allowed:**  
  Make sure to use the correct HTTP method for each endpoint (e.g., POST for `/api/analyze-resume`).

---

For any issues, please check the logs or open an issue in your repository.