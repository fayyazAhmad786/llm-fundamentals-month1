import ollama
import json

response = ollama.chat(
    model='llama3.2',
    messages=[
        {
            'role': 'user',
            'content': '''Extract the following into JSON with keys "name", "age", "city".
Return ONLY valid JSON, no other text.

Text: "My name is Ahmed, I am 32 years old and I live in Lahore."'''
        }
    ]
)

raw_text = response['message']['content']
print("Raw output:", raw_text)

# Try to parse it as actual JSON
data = json.loads(raw_text)
print("Parsed name:", data['name'])
print("Parsed age:", data['age'])
print("Parsed city:", data['city'])