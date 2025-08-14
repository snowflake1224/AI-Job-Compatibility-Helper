import os
import io
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import Optional
from dotenv import load_dotenv
import PyPDF2
from processor import generate_questions

# Load environment
load_dotenv()

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Preloaded job descriptions
JOB_DESCRIPTIONS = {
    "Frontend Developer": """
        Required Skills:
        - Proficient in HTML, CSS, and JavaScript (ES6+)
        - Experience with React, Vue.js, or Angular frameworks
        - Knowledge of responsive design principles
        - Familiarity with state management (Redux, Vuex)
        - Experience with build tools (Webpack, Babel)
        
        Responsibilities:
        - Develop user-facing features using modern frameworks
        - Optimize applications for maximum speed and scalability
        - Collaborate with UX/UI designers to implement designs
        - Write unit and integration tests (Jest, Cypress)
        - Participate in code reviews and team meetings
        
        Qualifications:
        - 3+ years of professional frontend development experience
        - Bachelor's degree in Computer Science or related field
        - Portfolio demonstrating previous work
    """,
    "Backend Developer": """
        Required Skills:
        - Proficient in Python, Java, or Node.js
        - Experience with web frameworks (Django, Flask, Spring Boot)
        - Database design (SQL and NoSQL databases)
        - API development (REST, GraphQL)
        - Knowledge of cloud platforms (AWS, Azure, GCP)
        
        Responsibilities:
        - Design and implement server-side logic
        - Build reusable code and libraries for future use
        - Implement security and data protection measures
        - Optimize applications for maximum speed and scalability
        - Integrate with third-party services and APIs
        
        Qualifications:
        - 4+ years of backend development experience
        - Experience with containerization (Docker, Kubernetes)
        - Understanding of CI/CD pipelines
        - Bachelor's degree in Computer Science or equivalent
    """,
    "Full Stack Developer": """
        Required Skills:
        - Proficient in both frontend (React/Angular) and backend (Node.js/Python)
        - Experience with database systems (PostgreSQL, MongoDB)
        - Knowledge of cloud services (AWS, Azure)
        - Understanding of DevOps practices
        - Familiarity with microservices architecture
        
        Responsibilities:
        - Develop end-to-end features across the stack
        - Design and implement APIs for frontend consumption
        - Optimize applications for performance and scalability
        - Collaborate with product and design teams
        - Participate in all phases of the development lifecycle
        
        Qualifications:
        - 5+ years of full-stack development experience
        - Portfolio demonstrating full-stack projects
        - Experience with test-driven development
        - Bachelor's degree in Computer Science or equivalent
    """,
    "DevOps Engineer": """
        Required Skills:
        - Experience with cloud platforms (AWS, Azure, GCP)
        - Infrastructure as Code (Terraform, CloudFormation)
        - CI/CD pipeline implementation (Jenkins, GitLab CI)
        - Container orchestration (Kubernetes, Docker Swarm)
        - Monitoring and logging tools (Prometheus, ELK stack)
        
        Responsibilities:
        - Design and maintain cloud infrastructure
        - Implement and manage CI/CD pipelines
        - Automate deployment and configuration processes
        - Monitor system performance and reliability
        - Ensure security best practices are implemented
        
        Qualifications:
        - 4+ years in DevOps or infrastructure role
        - Relevant cloud certifications (AWS, Azure)
        - Experience with scripting languages (Python, Bash)
        - Bachelor's degree in Computer Science or equivalent
    """
}

# Security setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# User model
class User(BaseModel):
    username: str
    hashed_password: str

class UserInDB(User):
    pass

class Token(BaseModel):
    access_token: str
    token_type: str

# Fake DB (replace with real DB in production)
fake_users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("adminpassword")
    }
}

# Create app
app = FastAPI()

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)

def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# API Endpoints
@app.post("/signup")
async def signup(username: str, password: str):
    if username in fake_users_db:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_password = pwd_context.hash(password)
    fake_users_db[username] = {
        "username": username,
        "hashed_password": hashed_password,
    }
    return {"message": "User created successfully"}

@app.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/job_descriptions")
async def get_job_descriptions():
    return JOB_DESCRIPTIONS

@app.post("/generate_questions")
async def generate_interview_questions(
    resume: UploadFile = File(...),
    job_role: str = Form(...),
    num_questions: int = Form(...),
    token: str = Depends(oauth2_scheme)
):
    # Verify token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    
    # Validate job role
    if job_role not in JOB_DESCRIPTIONS:
        raise HTTPException(status_code=400, detail="Invalid job role selected")
    
    # Read and parse PDF
    contents = await resume.read()
    pdf_reader = PyPDF2.PdfReader(io.BytesIO(contents))
    resume_text = ""
    for page in range(len(pdf_reader.pages)):
        resume_text += pdf_reader.pages[page].extract_text()
    
    # Generate questions
    questions = generate_questions(
        resume_text=resume_text,
        job_desc=JOB_DESCRIPTIONS[job_role],
        num_questions=num_questions
    )
    
    return {"questions": questions}

# Serve frontend
@app.get("/")
async def main():
    with open("frontend/index.html") as f:
        return HTMLResponse(f.read())

@app.get("/style.css")
async def style():
    with open("frontend/style.css") as f:
        return Response(f.read(), media_type="text/css")

@app.get("/script.js")
async def script():
    with open("frontend/script.js") as f:
        return Response(f.read(), media_type="application/javascript")