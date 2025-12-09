import os
from dotenv import load_dotenv
import logging
from openai import OpenAI
import tiktoken

logger = logging.getLogger(__name__)

load_dotenv()

# OpenAI API configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# Initialize OpenAI client
client = None
if OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)


def truncate_text_by_tokens(text: str, max_tokens: int, model: str = "gpt-3.5-turbo") -> str:
    """
    Truncate text to fit within token limit.
    Uses tiktoken to accurately count tokens.
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
        tokens = encoding.encode(text)
        
        if len(tokens) <= max_tokens:
            return text
        
        # Truncate to max_tokens
        truncated_tokens = tokens[:max_tokens]
        return encoding.decode(truncated_tokens)
    except Exception as e:
        logger.warning(f"Error using tiktoken, falling back to character-based truncation: {e}")
        # Fallback: rough estimate (1 token ≈ 4 characters)
        max_chars = max_tokens * 4
        if len(text) <= max_chars:
            return text
        return text[:max_chars]


def answer_question(document_text: str, question: str) -> str:
    """
    Answer a question about a document using OpenAI API.
    """
    if not client:
        logger.error("OpenAI API key not configured")
        return "Error: OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
    
    # Model context limits (approximate)
    # gpt-3.5-turbo: 16385 tokens
    # gpt-4: 8192 tokens (older) or 8192+ for newer versions
    model_limits = {
        "gpt-3.5-turbo": 16385,
        "gpt-4": 8192,
        "gpt-4-turbo": 128000,
        "gpt-4o": 128000,
    }
    
    # Get context limit for the model, default to 16385
    context_limit = model_limits.get(OPENAI_MODEL, 16385)
    
    # Reserve tokens for:
    # - System message: ~20 tokens
    # - Prompt template: ~50 tokens
    # - Question: ~50-200 tokens (estimate)
    # - Response: max_tokens (500)
    # - Buffer: ~500 tokens
    reserved_tokens = 20 + 50 + 200 + 500 + 500  # ~1270 tokens
    max_document_tokens = context_limit - reserved_tokens
    
    # Truncate document text if needed
    truncated_document = truncate_text_by_tokens(document_text, max_document_tokens, OPENAI_MODEL)
    
    if len(truncated_document) < len(document_text):
        logger.warning(f"Document truncated from {len(document_text)} to {len(truncated_document)} characters to fit context limit")
    
    prompt = f"""You are a document analysis assistant. 

Answer the question using ONLY the content inside the document text.

If the answer is not found, respond: "Not found."

Document:

{truncated_document}

Question:

{question}
"""
    
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a document analysis assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content.strip()
        return answer if answer else "Not found."
        
    except Exception as e:
        logger.error(f"OpenAI API error: {str(e)}")
        return f"Error processing question: {str(e)}"

