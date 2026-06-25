import ollama
import json
from pydantic import BaseModel

# Define the exact shape we expect
class Person(BaseModel):
    name: str
    age: int
    city: str

def extract_person(text):
    response = ollama.chat(
        model='llama3.2',
        messages=[
            {
                'role': 'user',
                'content': f'''Extract the following into JSON with keys "name", "age", "city".
Return ONLY valid JSON, no other text.

Text: "{text}"'''
            }
        ]
    )

    raw_text = response['message']['content']

    try:
        data = json.loads(raw_text)
        person = Person(**data)  # validates types match: age must be int, etc.
        return person
    except (json.JSONDecodeError, ValueError) as e:
        print("Failed to parse/validate:", e)
        print("Raw output was:", raw_text)
        return None


result = extract_person("My name is Ahmed, I am 32 years old and I live in Lahore.")
if result:
    print("Valid person object:", result)
    print("Name:", result.name)
    print("Age:", result.age)