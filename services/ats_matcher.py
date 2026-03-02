import os
import asyncio
import time

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.schema.jd_match_schema import JDMatchResult



MAX_CHARS = 12000


# Gemini init
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


# Prompt
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an ATS job matcher.

Compare the resume and job description carefully.

Calculate:

- match_percentage (0–100)
- matched_requirements
- missing_requirements
- match_summary

Be accurate and objective.
"""
),
(
"human",
"""
Resume:
{resume_text}

Job Description:
{jd_text}
"""
)
]
)

# Chain
chain = prompt | llm.with_structured_output(JDMatchResult)


# Text extraction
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
        raise Exception("Unsupported file")

    return text[:MAX_CHARS]


# Main function
async def match_resume_to_jd(file_path: str, jd_text: str):

    loop = asyncio.get_event_loop()

    t1 = time.time()

    resume_text = await loop.run_in_executor(
        None,
        extract_text,
        file_path
    )

    result = await chain.ainvoke(
        {
            "resume_text": resume_text,
            "jd_text": jd_text
        }
    )

    print(f"ATS match took {time.time() - t1:.2f}s")

    return result.model_dump()