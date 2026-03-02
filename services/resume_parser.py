import os
import asyncio
import time
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from app.schema.document_schema import DocumentData


load_dotenv()

MAX_CHARS = 12000  # ~3000 tokens — enough for any resume

def _extract_text_from_file(file_path: str) -> str:
    """Fast text extraction: pymupdf for PDF, python-docx for DOCX."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        import fitz  # pymupdf — typically <0.5s
        doc = fitz.open(file_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text

    elif ext in (".docx", ".doc"):
        from docx import Document  # python-docx — typically <0.1s
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    else:
        raise ValueError(f"Unsupported file type: {ext}")

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
    max_retries=1,
)

# 4. Prompt
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an advanced ATS resume parser.

Extract ALL important information from the resume and return a VALID JSON object
with EXACTLY this structure:

Rules:
- Extract MULTIPLE entries wherever applicable
- Extract the candidate's current location and phone number ONLY from the contact/header section; DO NOT infer from education or other sections, and return empty string if not explicitly present.
- Extract certifications, languages, and training sections if present
- If a field is missing, return empty string or empty array
- Do NOT invent information
- Do NOT add extra top-level keys
- Normalize and deduplicate skills
- Return ONLY valid JSON

Additional ATS-focused instructions:
- Treat internships, industrial training, practical training, apprenticeships, and hands-on projects as experience
- Do NOT miss experience due to section names
- Prefer completeness over brevity

ATS Scoring Instructions:
- Calculate ATS score between 0 and 100
- Include ats_score, ats_score_breakdown, ats_strengths, ats_gaps, ats_recommendations

"""
        ),
        ("human", "{resume_text}")
    ]
)


# 5. Chain
chain = prompt | llm.with_structured_output(DocumentData)

def parse_resume(file_path: str) -> dict:
    text = _extract_text_from_file(file_path)[:MAX_CHARS]
    return chain.invoke({"resume_text": text})


async def parse_resume_async(file_path: str) -> dict:
    """Non-blocking: text extraction in thread pool, Gemini via ainvoke."""
    loop = asyncio.get_event_loop()

    t1 = time.time()
    text = await loop.run_in_executor(None, _extract_text_from_file, file_path)
    text = text[:MAX_CHARS]
    print(f"Text extraction took {time.time() - t1:.2f} seconds")

    t2 = time.time()
    response = await chain.ainvoke({"resume_text": text})
    print(f"Gemini processing took {time.time() - t2:.2f} seconds")
    return response