import spacy
import re
from typing import List, Dict, Any
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import PyPDF2
from docx import Document
import io
from pathlib import Path

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("Spacy model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load spacy model: {e}")
            raise

        # Common skills database - this would be expanded with more comprehensive skills
        self.common_skills = {
            "programming_languages": [
                "python", "java", "javascript", "typescript", "c++", "c#", "go", 
                "rust", "kotlin", "swift", "php", "ruby", "scala", "r", "matlab"
            ],
            "web_technologies": [
                "react", "angular", "vue", "node.js", "express", "django", "flask", 
                "spring boot", "asp.net", "laravel", "wordpress", "html", "css", 
                "sass", "less", "bootstrap", "tailwind"
            ],
            "databases": [
                "mysql", "postgresql", "mongodb", "redis", "cassandra", "dynamodb", 
                "sqlite", "oracle", "sql server", "elasticsearch"
            ],
            "cloud_platforms": [
                "aws", "azure", "google cloud", "gcp", "docker", "kubernetes", 
                "terraform", "jenkins", "gitlab ci", "github actions"
            ],
            "data_science": [
                "machine learning", "deep learning", "tensorflow", "pytorch", 
                "pandas", "numpy", "scikit-learn", "jupyter", "tableau", "power bi"
            ],
            "tools": [
                "git", "github", "gitlab", "jira", "confluence", "slack", "teams", 
                "figma", "sketch", "photoshop", "illustrator"
            ]
        }

        # Flatten skills for easier matching
        self.all_skills = []
        for category_skills in self.common_skills.values():
            self.all_skills.extend(category_skills)

    def extract_text_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""

    def extract_text_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(io.BytesIO(file_content))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            return ""

    def extract_text_from_file(self, file_content: bytes, filename: str) -> str:
        """Extract text based on file extension"""
        file_extension = Path(filename).suffix.lower()
        
        if file_extension == '.pdf':
            return self.extract_text_from_pdf(file_content)
        elif file_extension in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_content)
        else:
            # Assume it's plain text
            try:
                return file_content.decode('utf-8')
            except:
                return str(file_content)

    def extract_email(self, text: str) -> str:
        """Extract email from resume text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else ""

    def extract_phone(self, text: str) -> str:
        """Extract phone number from resume text"""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\d{10}'
        ]
        
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                return phones[0]
        return ""

    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text using NLP and keyword matching"""
        text_lower = text.lower()
        found_skills = []
        
        # Direct keyword matching
        for skill in self.all_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        # Use NLP to extract potential skills from text
        doc = self.nlp(text)
        
        # Extract noun phrases that might be skills
        for chunk in doc.noun_chunks:
            chunk_text = chunk.text.lower().strip()
            if len(chunk_text.split()) <= 3:  # Skills are usually 1-3 words
                # Check if it's a potential technical term
                if any(char.isalpha() for char in chunk_text) and len(chunk_text) > 2:
                    # Additional checks for technical terms
                    if (chunk_text not in ['experience', 'years', 'work', 'company', 'project'] 
                        and not chunk_text.isdigit()):
                        found_skills.append(chunk_text)
        
        # Remove duplicates and return
        return list(set(found_skills))

    def extract_experience_years(self, text: str) -> int:
        """Extract years of experience from resume"""
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'experience.*?(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*in'
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                try:
                    return int(matches[0])
                except ValueError:
                    continue
        return 0

    def extract_education(self, text: str) -> List[str]:
        """Extract education information from resume"""
        education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'diploma', 'certificate',
            'b.tech', 'm.tech', 'b.sc', 'm.sc', 'b.com', 'm.com', 'mba', 'bba'
        ]
        
        education = []
        text_lower = text.lower()
        
        for keyword in education_keywords:
            if keyword in text_lower:
                # Find the sentence containing the education keyword
                sentences = text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        education.append(sentence.strip())
                        break
        
        return list(set(education))

    def parse_resume(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Main function to parse resume and extract all relevant information"""
        try:
            # Extract text from file
            text = self.extract_text_from_file(file_content, filename)
            
            if not text or len(text.strip()) < 50:
                raise ValueError("Could not extract meaningful text from the resume")
            
            # Extract various components
            parsed_data = {
                "filename": filename,
                "email": self.extract_email(text),
                "phone": self.extract_phone(text),
                "skills": self.extract_skills(text),
                "experience_years": self.extract_experience_years(text),
                "education": self.extract_education(text),
                "raw_text": text[:500] + "..." if len(text) > 500 else text  # Truncate for storage
            }
            
            logger.info(f"Successfully parsed resume: {filename}")
            logger.info(f"Extracted skills: {parsed_data['skills'][:10]}")  # Log first 10 skills
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing resume {filename}: {e}")
            raise


class JobMatcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
        
        # Sample job database - in production this would come from a database
        self.job_database = [
            {
                "id": "1",
                "title": "Full Stack Developer",
                "company": "Tech Corp",
                "required_skills": [
                    "javascript", "react", "node.js", "python", "mongodb", "express", 
                    "html", "css", "git", "aws"
                ],
                "preferred_skills": ["typescript", "docker", "kubernetes", "redux"],
                "experience_required": 3,
                "description": "We are looking for a Full Stack Developer with experience in modern web technologies."
            },
            {
                "id": "2", 
                "title": "Data Scientist",
                "company": "AI Innovations",
                "required_skills": [
                    "python", "machine learning", "pandas", "numpy", "scikit-learn", 
                    "tensorflow", "sql", "jupyter", "statistics"
                ],
                "preferred_skills": ["pytorch", "deep learning", "aws", "docker"],
                "experience_required": 2,
                "description": "Join our AI team to build cutting-edge machine learning models."
            },
            {
                "id": "3",
                "title": "DevOps Engineer", 
                "company": "Cloud Solutions",
                "required_skills": [
                    "aws", "docker", "kubernetes", "jenkins", "terraform", "linux", 
                    "git", "python", "bash"
                ],
                "preferred_skills": ["ansible", "prometheus", "grafana", "helm"],
                "experience_required": 4,
                "description": "Looking for DevOps engineer to manage our cloud infrastructure."
            },
            {
                "id": "4",
                "title": "Frontend Developer",
                "company": "UX Design Co",
                "required_skills": [
                    "react", "javascript", "html", "css", "typescript", "redux",
                    "sass", "webpack", "git"
                ],
                "preferred_skills": ["vue", "angular", "figma", "jest"],
                "experience_required": 2,
                "description": "Create beautiful and responsive user interfaces."
            },
            {
                "id": "5",
                "title": "Backend Developer",
                "company": "Server Systems",
                "required_skills": [
                    "java", "spring boot", "mysql", "redis", "microservices", 
                    "rest api", "git", "junit"
                ],
                "preferred_skills": ["kafka", "elasticsearch", "docker", "aws"],
                "experience_required": 3,
                "description": "Build scalable backend systems and APIs."
            }
        ]

    def calculate_skill_match_score(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """Calculate how well resume skills match job requirements"""
        if not resume_skills or not job_skills:
            return 0.0
        
        # Convert to lowercase for matching
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        job_skills_lower = [skill.lower() for skill in job_skills]
        
        # Count matching skills
        matches = sum(1 for skill in job_skills_lower if skill in resume_skills_lower)
        
        # Calculate match percentage
        match_score = matches / len(job_skills_lower)
        return match_score

    def find_matching_jobs(self, parsed_resume: Dict[str, Any], top_k: int = 3) -> List[Dict[str, Any]]:
        """Find the best matching jobs for a given resume"""
        resume_skills = parsed_resume.get("skills", [])
        resume_experience = parsed_resume.get("experience_years", 0)
        
        job_scores = []
        
        for job in self.job_database:
            # Calculate skill match score
            required_skill_score = self.calculate_skill_match_score(resume_skills, job["required_skills"])
            preferred_skill_score = self.calculate_skill_match_score(resume_skills, job["preferred_skills"])
            
            # Experience score (penalize if under-qualified, bonus if over-qualified)
            exp_diff = resume_experience - job["experience_required"]
            if exp_diff >= 0:
                experience_score = min(1.0, 1.0 + exp_diff * 0.1)  # Small bonus for extra experience
            else:
                experience_score = max(0.3, 1.0 + exp_diff * 0.2)  # Penalty for less experience
            
            # Overall score calculation
            overall_score = (
                required_skill_score * 0.6 +  # Required skills are most important
                preferred_skill_score * 0.2 +  # Preferred skills are nice to have
                experience_score * 0.2          # Experience matters
            )
            
            # Find missing skills for gap analysis
            missing_required_skills = [
                skill for skill in job["required_skills"] 
                if skill.lower() not in [s.lower() for s in resume_skills]
            ]
            
            missing_preferred_skills = [
                skill for skill in job["preferred_skills"]
                if skill.lower() not in [s.lower() for s in resume_skills]
            ]
            
            job_match = {
                "job": job,
                "overall_score": overall_score,
                "required_skill_match": required_skill_score,
                "preferred_skill_match": preferred_skill_score,
                "experience_score": experience_score,
                "missing_required_skills": missing_required_skills,
                "missing_preferred_skills": missing_preferred_skills,
                "matching_skills": [
                    skill for skill in job["required_skills"] + job["preferred_skills"]
                    if skill.lower() in [s.lower() for s in resume_skills]
                ]
            }
            
            job_scores.append(job_match)
        
        # Sort by overall score and return top K
        job_scores.sort(key=lambda x: x["overall_score"], reverse=True)
        return job_scores[:top_k]

    def generate_upskilling_suggestions(self, job_matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate upskilling suggestions based on job matches"""
        # Collect all missing skills from top job matches
        all_missing_skills = []
        skill_frequency = {}
        
        for match in job_matches:
            missing_skills = match["missing_required_skills"] + match["missing_preferred_skills"]
            all_missing_skills.extend(missing_skills)
            
            for skill in missing_skills:
                skill_frequency[skill] = skill_frequency.get(skill, 0) + 1
        
        # Sort skills by frequency (most demanded skills first)
        sorted_skills = sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True)
        
        # Generate learning suggestions
        learning_suggestions = []
        for skill, frequency in sorted_skills[:8]:  # Top 8 most needed skills
            suggestion = {
                "skill": skill,
                "demand_frequency": frequency,
                "priority": "High" if frequency >= 2 else "Medium",
                "learning_resources": self.get_learning_resources(skill)
            }
            learning_suggestions.append(suggestion)
        
        return {
            "total_missing_skills": len(set(all_missing_skills)),
            "top_skills_to_learn": learning_suggestions,
            "overall_recommendation": self.generate_overall_recommendation(job_matches, learning_suggestions)
        }

    def get_learning_resources(self, skill: str) -> List[str]:
        """Get learning resource suggestions for a skill"""
        # This would be expanded with more comprehensive resources
        resource_map = {
            "python": ["Python.org tutorial", "Codecademy Python", "Python Crash Course book"],
            "javascript": ["MDN Web Docs", "JavaScript.info", "Eloquent JavaScript book"],
            "react": ["React Official Docs", "React Tutorial", "Full Stack Open"],
            "machine learning": ["Coursera ML Course", "Kaggle Learn", "Hands-On ML book"],
            "aws": ["AWS Free Tier", "AWS Training", "Cloud Practitioner certification"],
            "docker": ["Docker Official Tutorial", "Docker for Beginners", "Play with Docker"],
            "kubernetes": ["Kubernetes.io tutorials", "K8s by Example", "CKAD certification"]
        }
        
        return resource_map.get(skill.lower(), ["Google search", "YouTube tutorials", "Online courses"])

    def generate_overall_recommendation(self, job_matches: List[Dict[str, Any]], learning_suggestions: List[Dict[str, Any]]) -> str:
        """Generate an overall career recommendation"""
        if not job_matches:
            return "Consider broadening your skill set to match more job opportunities."
        
        best_match = job_matches[0]
        best_score = best_match["overall_score"]
        
        if best_score >= 0.8:
            return f"Excellent match! You're well-qualified for {best_match['job']['title']} roles. Consider applying immediately."
        elif best_score >= 0.6:
            return f"Good match for {best_match['job']['title']} roles. Focus on learning the missing required skills to strengthen your profile."
        elif best_score >= 0.4:
            return f"Moderate match. Consider gaining experience in key skills for {best_match['job']['title']} or explore related roles that better match your current skills."
        else:
            return "Consider significant upskilling or exploring different career paths that better align with your current skill set."