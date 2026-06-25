import ollama

response = ollama.chat(
    model='llama3.2',
    messages=[{'role': 'user', 'content': 'Write one creative sentence about rain.'}],
    options={'temperature': 0.2}
)
print("Low temperature (0.2):", response['message']['content'])

response2 = ollama.chat(
    model='llama3.2',
    messages=[{'role': 'user', 'content': 'Write one creative sentence about rain.'}],
    options={'temperature': 1.5}
)
print("High temperature (1.5):", response2['message']['content'])