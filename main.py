import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# === Step 1: Set API key ===
# Replace with your actual key

# === Step 2: Initialize Groq Compound ===
# 'groq/compound' is the model name used for general-purpose reasoning and summarization
llm = ChatGroq(model="openai/gpt-oss-120b")
def get_weather(country: str) -> str:
  return f"The weather in {country} is sunny with a high of 75°F."

# llm.bind_tools([get_weather])
llm_with_tools = llm.bind_tools([get_weather])
response = llm_with_tools.invoke("What's the weather like today in New York?")

for tool_call in response.tool_calls:
    print(f"Tool: {tool_call['name']}")
    print(f"Args: {tool_call['args']}")
    print(f"ID: {tool_call['id']}")

print("Final Response:", response)