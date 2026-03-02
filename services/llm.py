import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from services.prompt import prompt_template

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7
)

parser = StrOutputParser()

def invoke_chain(input_data: dict) -> str:
    try:
        chain = prompt_template | llm | parser
        return chain.invoke({"job_data_context": input_data})
    except Exception as e:
        raise RuntimeError(f"Error invoking chain: {str(e)}")


async def invoke_chain_async(input_data: dict) -> str:
    try:
        chain = prompt_template | llm | parser
        return await chain.ainvoke({"job_data_context": input_data})
    except Exception as e:
        raise RuntimeError(f"Error invoking chain: {str(e)}")
