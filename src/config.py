import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from deepagents.backends.filesystem import FilesystemBackend

# Load environment variables
load_dotenv()

# 1. Setup Filesystem Backend (The Agent's Sandbox)
# This maps the agent's "/" to your local "./workspace" folder
FS_BACKEND = FilesystemBackend(root_dir="/Users/cmtest/Desktop/Long_Doc_Agent/workspace", virtual_mode=True)
if not os.path.exists("/Users/cmtest/Desktop/Long_Doc_Agent/workspace"):
    os.makedirs("/Users/cmtest/Desktop/Long_Doc_Agent/workspace")

# 2. Initialize Model (Gemini 2.5 Flash)
# Optimized for high-speed agentic loops and long context
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-pro", 
    temperature=0.0,
    max_output_tokens=8192,
)
