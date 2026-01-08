import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain.tools import tool
from tool.schoolopy_helper import get_schoolopy_tools
from tool.curated_tools import get_curated_tools
from tool.tool_helper import get_tool_helper_tools
from tool.google_calendar_tools import get_google_calendar_tools

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
LLM_PROVIDER = "openai"

# Define a simple tool for the agent


@tool
def get_weather(location: str) -> str:
    """Get weather information for a location."""
    return f"Weather in {location}: Sunny, 72°F"


# Initialize the LLM with a valid Groq model
if LLM_PROVIDER == "groq":
    api_key = os.getenv("GROQ_API_KEY")
elif LLM_PROVIDER == "openai":
    api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found in environment variables. Please check your .env file."
    )

if LLM_PROVIDER == "groq":
    # type: ignore # Using a valid Groq model
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0, api_key=api_key)
elif LLM_PROVIDER == "openai":
    llm = ChatOpenAI(model="gpt-5.1", api_key=api_key)  # type: ignore

# Create a chat prompt template
system_prompt = "You are a helpful AI assistant. Answer questions clearly and concisely. Make sure to check the date before doing anything. Most tool calls will involve retrieving user information from get_me and get_sections and likewise, so make sure all that information is on hand. When checking assignments only, use google calendar to get schoology assignments. It's not in the primary calendar, so make sure to retrieve all of them. DO NOT use the schoology tools to retrieve assignments, but grades are fine."

# Create the agent with tools
curated_tools = get_curated_tools()
schoolopy_tools = get_schoolopy_tools()
tool_helper_tools = get_tool_helper_tools()
try:
    google_calendar_tools = get_google_calendar_tools()
    tools = curated_tools + schoolopy_tools + tool_helper_tools + google_calendar_tools
except ImportError:
    # If Google Calendar tools fail to import, continue without them
    print(
        "Google Calendar tools not available. Continuing without Google Calendar integration."
    )
    tools = curated_tools + schoolopy_tools + tool_helper_tools
agent = create_agent(llm, tools=tools, system_prompt=system_prompt)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data received"}), 400

        user_message = data.get("message", "")
        message_history = data.get("history", [])

        if not user_message.strip():
            return jsonify({"error": "Empty message"}), 400

        # Convert message history to LangChain message objects
        from langchain_core.messages import HumanMessage, AIMessage

        messages = []

        for msg in message_history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "ai":
                messages.append(AIMessage(content=msg["content"]))

        # Add the current user message to the list
        messages.append(HumanMessage(content=user_message))
        print(messages)

        # Get response from the agent
        # print("Messages sent to agent:", messages)
        response = agent.invoke({"messages": messages})

        # Extract the response content
        response_content = (
            response.get("messages", [{}])[-1].content
            if response.get("messages")
            else "No response generated"
        )

        # print("Response:", response)

        return jsonify({"response": response_content, "status": "success"})

    except Exception as e:
        return jsonify({"error": str(e), "status": "error"}), 500


@app.route("/todo-list")
def todo_list_page():
    return render_template("todo_list.html")


@app.route("/get-todo-list", methods=["GET"])
def get_todo_list():
    try:
        # Read the content of the todo list file
        with open("data/todolist.txt", "r") as f:
            content = f.read()

        return jsonify({"content": content, "status": "success"})
    except FileNotFoundError:
        # If file doesn't exist, return a default message
        return jsonify(
            {
                "content": "# Todo List\nThis is a simple plain text todo list.\n",
                "status": "success",
            }
        )
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"}), 500


@app.route("/edit-todo-list", methods=["POST"])
def edit_todo_list_route():
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data received"}), 400

        content = data.get("content", "")

        # Write the content to the todo list file
        with open("data/todolist.txt", "w") as f:
            f.write(content)

        return jsonify(
            {"response": "Todo list updated successfully", "status": "success"}
        )
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8080)
