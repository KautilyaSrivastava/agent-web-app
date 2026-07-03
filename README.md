# Environmental Research Agent (Web App) - Deployed (https://daily-weather-activity-28hjzxk54ryawyxbgzfru4.streamlit.app/)

A live web app that helps you plan outdoor activities by checking real-time environmental conditions. Type what you're planning and where, and an AI agent decides what data it needs, fetches it live, and gives you practical advice, all in your browser.

This is the web version of my command-line Environmental Research Agent, rebuilt with a Streamlit front-end so anyone can use it without touching code.

## What makes this an "agent"
Unlike a chatbot that only answers questions, this app takes actions. The AI decides which tools to use for each request, the code runs those tools to gather live data, and the AI then reasons over the real results to give grounded advice. This is the decide -> act -> observe -> respond loop behind modern AI agents.

## What it does
- Provides a simple web interface: type a request, click a button, get advice
- Uses an AI model to decide which tools are needed and for which city
- Runs the chosen tools to fetch live data:
  - Air quality tool (real-time pollution index)
  - Weather tool (current temperature and conditions)
- Feeds the real data back to the AI to generate friendly, practical advice
- Shows the live data and advice clearly on the page

## Robustness
- Handles unrecognized input and gibberish
- Detects missing or fake city names and responds honestly
- Distinguishes "I have no tool for that" from "I couldn't find that city"
- Catches API failures and rate limits gracefully instead of crashing
- Runs all AI calls only on button click, to avoid wasted requests

## What I learned
- Building a web front-end for a Python app using Streamlit (no HTML/CSS/JS needed)
- The front-end vs back-end split, and how a web app re-runs its script on each interaction
- Reusing existing agent logic unchanged behind a new interface
- Managing API keys securely with a .env file locally and secret settings when deployed

## How to run it locally
1. Get a free Gemini API key from Google AI Studio and a free OpenWeatherMap API key
2. Create a .env file in the project folder with two lines: GEMINI_API_KEY=your_gemini_key and OPENWEATHER_API_KEY=your_openweather_key
3. Install dependencies: py -m pip install streamlit google-genai python-dotenv requests
4. Run the app: py -m streamlit run app.py
5. Your browser will open the app automatically

## Tech used
- Python
- Streamlit (web interface)
- Google Gemini API (tool-use decisions and advice generation)
- OpenWeatherMap API (live air quality and weather data)
- Agent architecture with structured JSON tool selection