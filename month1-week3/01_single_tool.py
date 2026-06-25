import ollama

# Step 1: define a real Python function the model can call
def get_weather(city: str) -> str:
    # This is fake data for now, just to learn the pattern
    fake_data = {
        "Lahore": "32°C, sunny",
        "Hafizabad": "30°C, partly cloudy",
        "Karachi": "35°C, humid"
    }
    return fake_data.get(city, "No data available for this city")


# Step 2: describe the tool to the model (so it knows it exists and how to use it)
tools = [
    {
        'type': 'function',
        'function': {
            'name': 'get_weather',
            'description': 'Get current weather for a given city',
            'parameters': {
                'type': 'object',
                'properties': {
                    'city': {
                        'type': 'string',
                        'description': 'The city name, e.g. Lahore'
                    }
                },
                'required': ['city']
            }
        }
    }
]

# Step 3: send the user's question along with the available tools
response = ollama.chat(
    model='llama3.2',
    messages=[{'role': 'user', 'content': 'What is the weather in Hafizabad?'}],
    tools=tools
)

print(response['message'])