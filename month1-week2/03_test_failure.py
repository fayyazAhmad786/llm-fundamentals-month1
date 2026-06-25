import json
from pydantic import BaseModel

class Person(BaseModel):
    name: str
    age: int
    city: str

# Simulate a bad response from the model (age as text, not a number)
bad_response = '{"name": "Ahmed", "age": "thirty-two", "city": "Lahore"}'

try:
    data = json.loads(bad_response)
    person = Person(**data)
    print("Valid:", person)
except (json.JSONDecodeError, ValueError) as e:
    print("Caught the error:", e)