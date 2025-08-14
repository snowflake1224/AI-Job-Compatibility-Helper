# InterviewGen AI - Intelligent HR Assistant

## Overview
Advanced recruitment system that generates personalized interview questions by analyzing job descriptions against candidate resumes. 
Leverages Google Gemini's generative AI for skill-gap analysis and question generation with secure document processing.

## GENAI Internship Relevance
- 🔍 Demonstrates real-world LangChain/Gemini integration for HR tech
- 🤖 Implements prompt engineering for resume-JD semantic analysis
- 📊 Showcases full-stack AI pipeline from PDF input to structured output
- ⚙️ Solves skill-mapping challenges using generative AI techniques

## Key Features
- 📄 Smart resume parsing (PDF text extraction)
- 🎯 Job-specific question generation
- 🔍 Skill-gap analysis between resume and JD
- 🔐 JWT-secured API endpoints
- 📥 Downloadable question banks (TXT format)

## Tech Stack
- **Frontend**: Vanilla JS + HTML5 + CSS3
- **Backend**: FastAPI + Python 3.10
- **AI Engine**: LangChain + Google Gemini Pro
- **Deployment**: Docker + Render.com

## Installation
```bash
# Build and run with Docker
docker build -t interview-gen .
docker run -d -p 8000:8000 --env-file .env --name interview-app interview-gen

# Local access
http://localhost:8000
```

## Architecture
1. PDF resume parsing with PyPDF2
2. JWT-secured API endpoints
3. Google Gemini prompt engineering:
    - Skills extraction
    - Experience gap analysis
    - Technical/behavioral question generation
4. Pre-loaded software job descriptions:
    - Frontend/Backend/Full Stack/DevOps

## Usage
1. Login with test credentials (admin/adminpassword)
2. Upload PDF resume
3. Select job role from dropdown
4. Choose question count (1-10)
5. Generate/download interview questions

## Deployment
**Render.com (Recommended):**
1. Create new Web Service
2. Connect GitHub repository
3. Set runtime to Docker
4. Add environment variables:
    - GEMINI_API_KEY
    - SECRET_KEY

**Fly.io Alternative:**
```bash
flyctl launch
flyctl secrets set GEMINI_API_KEY=xxx SECRET_KEY=yyy
flyctl deploy
```

## Ethical Compliance
- Ephemeral document processing (no storage)
- Secure JWT authentication
- Transparent AI-generated content
- User-controlled data retention

## Contributing
1. Fork repository
2. Create feature branch
3. Implement enhancements
4. Submit pull request

## License
MIT License

## Key Technical Highlights:
1. Docker deployment workflow
2. Render.com/Fly.io deployment options
3. JWT security implementation
4. Google Gemini API integration
5. Resume parsing architecture

## Actionable Sections:
1. One-command installation
2. Test credentials
3. Clear usage workflow
4. Production deployment steps

