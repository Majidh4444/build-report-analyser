"""
LLM Service Configuration
Handles the language model setup for the agent
"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()

# Get configuration from environment
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "anthropic/claude-3.5-sonnet")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))

# Validate API key
if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY not found in environment variables. "
        "Please set it in your .env file."
    )

# Initialize the LLM
llm = ChatOpenAI(
    model=MODEL_NAME,
    openai_api_key=OPENROUTER_API_KEY,
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=TEMPERATURE,
    max_tokens=4096,
)

print(f"✅ LLM Service initialized: {MODEL_NAME}")
