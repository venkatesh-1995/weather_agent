# Import Libraries

import os
import requests
import streamlit as st
from dotenv import load_dotenv

from langchain_openrouter import ChatOpenRouter
from langchain_tavily import TavilySearch
from langchain.tools import tool
from langchain.agents import create_agent

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="AI Weather Agent",
    page_icon="🌤️",
    layout="centered"
)

# Title
st.title("🌤️ AI Weather Assistant")
st.markdown("Ask anything about weather, cities, or general knowledge.")

# Initialize Tavily Search Tool
tavily_api_key = os.getenv("TAVILY_API_KEY")

search = TavilySearch(
    tavily_api_key=tavily_api_key
)

# Custom Weather Tool
@tool
def get_weather_data(city: str):
    """
    Fetch current weather information for a given city
    """

    url = f"https://api.weatherstack.com/current?access_key={os.getenv('weather_stack_api')}&query={city}"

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

# Initialize LLM
llm = ChatOpenRouter(
    model="openai/gpt-4o",
    openrouter_api_key=os.getenv("openrouter_api_key"),
    temperature=0.2,
    max_tokens=400
)

# Tools
tools = [search, get_weather_data]

# Create Agent
agent = create_agent(
    model=llm,
    tools=tools
)

# User Input
user_query = st.text_input(
    "Enter your question:",
    placeholder="Example: What is the weather in Bengaluru?"
)

# Button
if st.button("Ask Agent"):

    if user_query.strip() == "":
        st.warning("Please enter a question.")
    else:

        with st.spinner("Thinking..."):

            try:

                response = agent.invoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": user_query
                            }
                        ]
                    }
                )

                final_response = response["messages"][-1].content

                st.success("Response Generated")

                st.markdown("## 🤖 Agent Response")
                st.write(final_response)

            except Exception as e:
                st.error(f"Error: {str(e)}")