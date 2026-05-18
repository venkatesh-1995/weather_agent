# Import libaries 

import os
import certifi
import requests
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
from langchain_tavily import TavilySearch
from langchain.tools import tool
from langchain.agents import create_agent

load_dotenv()


# Initialize the tavily search tool

tavily_api_key = os.getenv("TAVILY_API_KEY")
#print("Tavily API Key:", tavily_api_key)  # Debugging line to check if the API key is loaded correctly

search = TavilySearch(tavily_api_key=tavily_api_key)



@tool # Decorator to mark this function as a custom tool for the agent
def get_weather_data(city:str):
    "Fetch current weather information for a given city"
    
    url=f"https://api.weatherstack.com/current?access_key={os.getenv('weather_stack_api')}&query={city}"
    response=requests.get(url)
    
    data=response.json()
    
    if "current" not in data:
        return f"could not fetch weather data for {city}"
    
    return (
        f"city:{city}\n"
        f"Temperature:{data["current"]["temperature"]}°C\n"
        f"Weather:{data["current"]["weather_descriptions"][0]}\n"
        f"Humidity:{data["current"]["humidity"]}%\n"
    )
    
# Initialize the OpenRouter LLM 
llm = ChatOpenRouter(model="gpt-4o", openrouter_api_key=os.getenv("openrouter_api_key"),temperature=0.2,max_tokens=1000)

# prompt template for the agent
from langchainhub import Client

client = Client()

prompt = client.pull("hwchase17/react")


# Acess the tools
tools=[search,get_weather_data]

# Create the agent
agent=create_agent(model=llm, tools=tools,system_prompt=prompt)


# Execute Agent
response = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is  capital of India and what is the current weather?"
                
            }
        ]
    }
)
print("\n========================")

print("Final Response:")
print("\n========================")

print(response["messages"][-1].content)
