import ollama

def get_weather(city: str) -> str:
    fake_data = {
        "Lahore": "32°C, sunny",
        "Hafizabad": "30°C, partly cloudy",
        "Karachi": "35°C, humid"
    }
    return fake_data.get(city, "No data available for this city")

tools = [
    {
        'type': 'function',
        'function': {
            'name': 'get_weather',
            'description': 'Get current weather for a given city',
            'parameters': {
                'type': 'object',
                'properties': {
                    'city': {'type': 'string', 'description': 'The city name, e.g. Lahore'}
                },
                'required': ['city']
            }
        }
    }
]

messages = [{'role': 'user', 'content': 'What is the weather in Hafizabad?'}]

# Step 1: ask the model, giving it available tools
response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
model_message = response['message']

print("Model requested:", model_message.tool_calls)

# Step 2: actually run the requested function
if model_message.tool_calls:
    tool_call = model_message.tool_calls[0]
    city = tool_call.function.arguments['city']
    result = get_weather(city)
    print("Function result:", result)

    # Step 3: add both the model's request AND our function result to history
    messages.append(model_message)
    messages.append({
        'role': 'tool',
        'content': result,
        'tool_name': tool_call.function.name
    })

    # Step 4: ask again, now with the real data included
    final_response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
    print("Final answer:", final_response['message']['content'])