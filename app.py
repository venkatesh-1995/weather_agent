# main.py

import os
import requests
from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from langchain_openrouter import ChatOpenRouter
from langchain_tavily import TavilySearch
from langchain.tools import tool
from langchain.agents import create_agent

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Agent API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Initialize Tavily Search Tool
# -----------------------------

tavily_api_key = os.getenv("TAVILY_API_KEY")

search = TavilySearch(
    tavily_api_key=tavily_api_key
)

# -----------------------------
# Custom Weather Tool
# -----------------------------

@tool
def get_weather_data(city: str):
    """
    Fetch current weather information for a given city
    """

    url = (
        f"https://api.weatherstack.com/current"
        f"?access_key={os.getenv('WEATHER_STACK_API')}"
        f"&query={city}"
    )

    response = requests.get(url)
    data = response.json()

    if "current" not in data:
        return f"Could not fetch weather data for {city}"

    return (
        f"City: {city}\n"
        f"Temperature: {data['current']['temperature']}°C\n"
        f"Weather: {data['current']['weather_descriptions'][0]}\n"
        f"Humidity: {data['current']['humidity']}%\n"
    )

# -----------------------------
# Initialize LLM
# -----------------------------

llm = ChatOpenRouter(
    model="openai/gpt-4o",
    openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0.2,
    max_tokens=400
)

# -----------------------------
# Create Agent
# -----------------------------

tools = [search, get_weather_data]

agent = create_agent(
    model=llm,
    tools=tools
)

# -----------------------------
# API Route
# -----------------------------

@app.get("/chat")
def chat(query: str):

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        }
    )

    final_response = response["messages"][-1].content

    return {
        "query": query,
        "response": final_response
    }

# -----------------------------
# Run Server
# -----------------------------

# Run using:
# uvicorn main:app --reload