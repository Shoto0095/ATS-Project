import os
import asyncio
import time
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.schema.jd_match_schema import JDMatchResult


MAX_CHARS = 12000


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


# Prompt (SKILLS ONLY MATCHING)
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are a resume matcher.

Your task is to calculate jd_match_percentage using the rules below.

STEP 1: Calculate Skills Match Score (0–100)
Skills Match Score = (matched skills / total provided skills) × 100

STEP 2: Check if Job Description is provided

CASE A: If Job Description IS PROVIDED:
    - Calculate JD Relevance Score (0–100)
    - Highly relevant → 100
    - Partially relevant → 50
    - Unrelated → 0

    Final Score =
    (0.7 × Skills Match Score) + (0.3 × JD Relevance Score)

CASE B: If Job Description is NOT PROVIDED or is empty:
    Final Score = Skills Match Score

IMPORTANT RULES:
- Skills list is always primary
- If JD is missing, DO NOT reduce score
- Only use explicitly mentioned skills
- Do NOT invent skills

Return structured output with:
- jd_match_percentage
- matched_requirements
- missing_requirements
- match_summary
"""
        ),
        (
            "human",
            """
Resume:
{resume_text}

Provided Skills:
{skills_text}

Job Description:
{jd_text}
"""
        ),
    ]
)


# Chain
chain = prompt | llm.with_structured_output(JDMatchResult)


# Extract text from resume file
def extract_text(file_path: str):

    ext = file_path.lower().split(".")[-1]

    if ext == "pdf":

        import fitz

        doc = fitz.open(file_path)

        text = "\n".join(page.get_text() for page in doc)

        doc.close()

    elif ext in ["docx", "doc"]:

        from docx import Document

        doc = Document(file_path)

        text = "\n".join(p.text for p in doc.paragraphs)

    else:

        raise Exception("Unsupported file type")

    return text[:MAX_CHARS]


# Main matching function
async def match_resume_to_skills(file_path: str, skills_list: list[str], jd: Optional[str]=None):

    loop = asyncio.get_event_loop()

    start = time.time()

    # Extract resume text
    resume_text = await loop.run_in_executor(
        None,
        extract_text,
        file_path
    )

    # Convert skills list → text
    skills_text = ", ".join(skills_list)

    # Clean JD text
    jd_text = jd.strip() if jd else "Not provided"

    # Call Gemini
    result = await chain.ainvoke(
        {
            "resume_text": resume_text,
            "skills_text": skills_text,
                "jd_text": jd_text
        }
    )

    print(f"Skills match took {time.time() - start:.2f}s")

    return result.model_dump()