from fastapi import FastAPI, APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
from resume_parser import ResumeParser, JobMatcher

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Smart Resume Job Matcher", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize AI components
resume_parser = ResumeParser()
job_matcher = JobMatcher()

# Define Models
class ResumeAnalysisResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    email: str
    phone: str
    skills: List[str]
    experience_years: int
    education: List[str]
    job_matches: List[Dict[str, Any]]
    upskilling_suggestions: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

# Basic routes
@api_router.get("/")
async def root():
    return {"message": "Smart Resume Job Matcher API", "status": "active"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Resume analysis endpoint
@api_router.post("/analyze-resume", response_model=Dict[str, Any])
async def analyze_resume(file: UploadFile = File(...)):
    """
    Analyze uploaded resume and return job matches with skill gap analysis
    """
    try:
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        allowed_extensions = {'.pdf', '.docx', '.doc', '.txt'}
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        # Read file content
        file_content = await file.read()
        
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Parse resume
        parsed_resume = resume_parser.parse_resume(file_content, file.filename)
        
        # Find matching jobs
        job_matches = job_matcher.find_matching_jobs(parsed_resume)
        
        # Generate upskilling suggestions
        upskilling_suggestions = job_matcher.generate_upskilling_suggestions(job_matches)
        
        # Prepare result
        result = {
            "id": str(uuid.uuid4()),
            "filename": file.filename,
            "parsed_data": {
                "email": parsed_resume.get("email", ""),
                "phone": parsed_resume.get("phone", ""),
                "skills": parsed_resume.get("skills", []),
                "experience_years": parsed_resume.get("experience_years", 0),
                "education": parsed_resume.get("education", [])
            },
            "job_matches": [
                {
                    "job_title": match["job"]["title"],
                    "company": match["job"]["company"],
                    "overall_match_score": round(match["overall_score"] * 100, 1),
                    "required_skill_match": round(match["required_skill_match"] * 100, 1),
                    "preferred_skill_match": round(match["preferred_skill_match"] * 100, 1),
                    "experience_match": round(match["experience_score"] * 100, 1),
                    "matching_skills": match["matching_skills"],
                    "missing_required_skills": match["missing_required_skills"],
                    "missing_preferred_skills": match["missing_preferred_skills"],
                    "description": match["job"]["description"]
                }
                for match in job_matches
            ],
            "upskilling_suggestions": upskilling_suggestions,
            "summary": {
                "total_skills_found": len(parsed_resume.get("skills", [])),
                "best_match_score": round(job_matches[0]["overall_score"] * 100, 1) if job_matches else 0,
                "recommended_action": upskilling_suggestions.get("overall_recommendation", "")
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Store in database (optional) - Create a copy without ObjectId issues
        try:
            db_result = result.copy()
            # Ensure timestamp is properly serializable
            if 'timestamp' in db_result:
                db_result['timestamp'] = db_result['timestamp'].isoformat()
            await db.resume_analyses.insert_one(db_result)
            logging.info(f"Stored analysis result in database with ID: {result['id']}")
        except Exception as db_error:
            logging.warning(f"Failed to store in database: {db_error}")
            # Continue without failing the request
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error analyzing resume: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")

# Get job database endpoint
@api_router.get("/jobs")
async def get_available_jobs():
    """Get all available jobs in the database"""
    try:
        return {
            "jobs": job_matcher.job_database,
            "total_jobs": len(job_matcher.job_database)
        }
    except Exception as e:
        logging.error(f"Error fetching jobs: {e}")
        raise HTTPException(status_code=500, detail="Error fetching job data")

# Get analysis history
@api_router.get("/analysis-history")
async def get_analysis_history(limit: int = 10):
    """Get recent resume analysis history"""
    try:
        analyses = await db.resume_analyses.find().sort("timestamp", -1).limit(limit).to_list(limit)
        
        # Convert ObjectIds to strings and clean up data for JSON serialization
        clean_analyses = []
        for analysis in analyses:
            if "_id" in analysis:
                del analysis["_id"]
            # Convert timestamp back to datetime string if it's stored as datetime
            if "timestamp" in analysis and hasattr(analysis["timestamp"], "isoformat"):
                analysis["timestamp"] = analysis["timestamp"].isoformat()
            clean_analyses.append(analysis)
        
        return {
            "analyses": clean_analyses,
            "count": len(clean_analyses)
        }
    except Exception as e:
        logging.error(f"Error fetching analysis history: {e}")
        raise HTTPException(status_code=500, detail="Error fetching analysis history")

# Original status check endpoints (keeping for compatibility)
@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)