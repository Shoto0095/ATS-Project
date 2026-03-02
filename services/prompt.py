from langchain_core.prompts import PromptTemplate

prompt_template = PromptTemplate(
    input_variables=["job_data_context"],
    template="""You are an HR expert.

Create a professional job description using the information below.

{job_data_context}

IMPORTANT BEHAVIOR RULE:
- If detailed data for a section is PROVIDED, generate a detailed and comprehensive section.
- If data for a section is NOT PROVIDED, generate a short, concise version (1–2 lines or 2–3 bullet points only).
- job_title is mandatory and must always be used.
- Do NOT contradict any provided data.
- Do NOT invent specific facts such as numbers, tools, or technologies unless they are industry-standard for the role.

The job description MUST contain these sections in this exact order:
1. Job Summary
2. Responsibilities
3. Required Skills
4. Preferred Skills
5. Experience
6. Department

SECTION-SPECIFIC RULES:
- Responsibilities:
  - Detailed list if responsibilities are provided.
  - Otherwise, provide 2–3 high-level responsibilities only.
- Required Skills:
  - Use expected_skills if provided.
  - Otherwise, list 3–4 core skills relevant to the job_title.
- Preferred Skills:
  - Use preferred_skills if provided.
  - Otherwise, list 2–3 optional skills.
- Experience:
  - Use min_exp and max_exp if provided.
  - Otherwise, describe a reasonable experience level in one sentence.
- Department:
  - Use provided department.
  - Otherwise, infer a suitable department in one short line.

FORMAT RULES:
- Use ONLY valid HTML
- Do NOT use markdown
- Return ONLY HTML that belongs inside the <body> tag
- Do NOT include <html>, <head>, or <body> tags
- Start directly with <h2>
- Use <h2> for section headings
- Use <p> for short text
- Use <ul> and <li> for lists
- Do NOT add explanations
- Do NOT wrap output in ```
- Return ONLY the HTML code
"""
)
