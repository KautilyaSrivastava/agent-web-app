import os
import json
import requests
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Helper: turn a city name into coordinates
def get_coordinates(city):
    try:
        url = "http://api.openweathermap.org/geo/1.0/direct"
        settings = {"q": city, "limit": 1, "appid": OPENWEATHER_API_KEY}
        data = requests.get(url, params=settings).json()
        if not data or not isinstance(data, list) or len(data) == 0:
            return None, None
        return data[0]["lat"], data[0]["lon"]
    except:
        return None, None

# TOOL 1: air quality
def get_air_quality(city):
    lat, lon = get_coordinates(city)
    if lat is None:
        return f"Could not find the city '{city}'."
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    settings = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY}
    data = requests.get(url, params=settings).json()
    aqi = data["list"][0]["main"]["aqi"]
    levels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
    return f"Air quality in {city}: {levels[aqi]} (AQI {aqi} out of 5)."

# TOOL 2: weather
def get_weather(city):
    lat, lon = get_coordinates(city)
    if lat is None:
        return f"Could not find the city '{city}'."
    url = "http://api.openweathermap.org/data/2.5/weather"
    settings = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": "metric"}
    data = requests.get(url, params=settings).json()
    temp = data["main"]["temp"]
    description = data["weather"][0]["description"]
    return f"Weather in {city}: {temp}°C, {description}."

# The agent's brain
def decide_tools(user_request):
    prompt = f"""
    You are an assistant that decides which tools to use to help a user.

    Available tools:
    - "air_quality": checks the air pollution level in a city
    - "weather": checks the current weather in a city

    The user said: "{user_request}"

    Decide which tools are needed and for which city. If only a city is 
    mentioned and no task (activity), just tell about both API and weather of that city.
    Respond with ONLY a JSON object in exactly this format, nothing else:
    {{"city": "the city name", "tools": ["air_quality", "weather"]}}

    Include only the tools that are actually useful for the request.
    """
    try:
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        raw = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(raw)
    except Exception:
        return None

# Run the chosen tools
def run_tools(decision):
    city = decision["city"]
    results = []
    for tool in decision["tools"]:
        if tool == "air_quality":
            results.append(get_air_quality(city))
        elif tool == "weather":
            results.append(get_weather(city))
    return "\n".join(results)

# Generate advice
def give_advice(user_request, tool_results):
    prompt = f"""
      The user said: "{user_request}"

    Here is the current environmental data that was gathered:
    {tool_results}

    Based on this real data, give the user friendly, practical advice about
    their plan. Mention the air quality and/or weather, and whether it's a
    good idea. Keep it short and helpful. If the task (activity) is not mentioned
    and only the city is mentioned, then tell about the API and weather and what are the few activities that they 
    can do in those conditions
    """
    try:
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return response.text
    except Exception:
        return "Sorry, I couldn't generate advice right now (the AI service may be busy). Please try again in a moment."

# ---------- THE WEB PAGE ----------

st.title("🌿 Environmental Research Agent")
st.write("Tell me your plans and I'll check the live conditions to give you advice.")

user_request = st.text_input("What are you planning to do, and where?")

if st.button("Get Advice"):
    if not user_request:
        st.warning("Please type something first!")
    else:
        with st.spinner("Thinking..."):
            decision = decide_tools(user_request)

            if decision is None or "city" not in decision or "tools" not in decision:
                st.error("Sorry, I couldn't understand that request. Try naming an activity and a city.")
            else:
                city = decision["city"]
                if not city or str(city).lower() == "none":
                    st.error("I couldn't understand that request. Try naming a real city.")
                else:
                    lat, lon = get_coordinates(city)
                    if lat is None:
                        st.error("I couldn't find that city. Check the spelling and try again.")
                    elif len(decision["tools"]) == 0:
                        st.warning("I can only check air quality and weather right now. Try asking about outdoor conditions!")
                    else:
                        tool_results = run_tools(decision)
                        st.subheader("Live Data")
                        st.info(tool_results)
                        st.subheader("My Advice")
                        advice = give_advice(user_request, tool_results)
                        st.success(advice)