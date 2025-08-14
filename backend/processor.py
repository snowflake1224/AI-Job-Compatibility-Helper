import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import SystemMessage, HumanMessage
from dotenv import load_dotenv

load_dotenv()

def generate_questions(resume_text: str, job_desc: str, num_questions: int) -> str:
    llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=os.getenv("GEMINI_API_KEY"))
    
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content="""
            You are an experienced HR assistant specializing in technical recruitment.
            Generate custom interview questions based on the candidate's resume and the job description.
            Focus on skills, projects, and experience gaps.
            Include both technical and behavioral questions.
            Format the output with clear numbering.
        """),
        HumanMessage(content=f"""
        Job Description:
        {job_desc}
        
        Candidate Resume:
        {resume_text}
        
        Generate exactly {num_questions} interview questions that:
        1. Assess technical skills relevant to the job
        2. Explore projects mentioned in the resume
        3. Probe experience gaps between resume and job requirements
        4. Include behavioral questions about teamwork and problem-solving
        
        Structure the output as:
        [Technical Questions]
        1. ...
        2. ...
        
        [Behavioral Questions]
        1. ...
        2. ...
        """)
    ])
    
    response = llm.invoke(prompt.format_messages())
    return response.content