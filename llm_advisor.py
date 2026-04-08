import requests
import json
import re

# IMPORTANT: For production or GitHub, move this key to an environment variable (.env)
API_KEY = "AIzaSyCCEYcz6vDXpXmebctYhusWoWMXRPEobag"

def get_skin_advice(disease_name):
    """
    Connects to the Google Gemini 2.5 Flash API to generate 
    medical reasoning and advice for a specific skin condition.
    """
    
    # Using the latest Gemini 2.5 Flash endpoint for fast and accurate reasoning
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"
    
    headers = {'Content-Type': 'application/json'}
    
    # Prompt engineering to ensure the LLM returns a structured and valid JSON response
    prompt = f"""
    You are a professional Dermatologist Assistant.
    The user has been diagnosed with '{disease_name}' by a CNN model.
    Provide a professional analysis strictly in this JSON format:
    {{
        "recommendations": "Briefly explain the condition.",
        "next_steps": "Actionable steps like 'consult a specialist' or 'biopsy'.",
        "tips": "Home care or prevention tips."
    }}
    Ensure the output contains ONLY valid JSON and nothing else.
    """
    
    # Constructing the payload following the Google Generative AI schema
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    
    try:
        # Sending the POST request to Google API without external SDK dependencies
        response = requests.post(url, headers=headers, json=payload)
        response_data = response.json()
        
        # Debugging: Check for specific API errors in the response
        if 'error' in response_data:
            print(f"\n❌ Google API Error: {response_data['error'].get('message', 'Unknown')}\n")
            raise ValueError("Google API rejected the request.")
            
        # Ensure the expected 'candidates' field exists in the response
        if 'candidates' not in response_data:
            print(f"\n⚠️ Unexpected Response from Google: {response_data}\n")
            raise ValueError("No candidates found in API response.")
        
        # Extracting raw text content from the first response candidate
        text = response_data['candidates'][0]['content']['parts'][0]['text']
        
        # Using Regular Expressions to extract the JSON block from potential markdown text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            raise ValueError("No valid JSON found in LLM response text")
            
    except Exception as e:
        # Fallback mechanism: Returns a static professional response if the API call fails
        print(f"Direct API Error Details: {e}")
        return {
            "recommendations": f"The model successfully detected {disease_name}.",
            "next_steps": "Please visit a certified dermatologist for a proper clinical checkup.",
            "tips": "Avoid scratching the affected area and keep it clean and dry."
        }