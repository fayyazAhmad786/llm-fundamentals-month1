import ollama

# --- Step 1: Mock dataset, shaped like real ACAG case records ---

mock_cases = [
    {"case_id": "C-101", "cnic": "34101-1234567-1", "status": "Pending", "inspector": "Khan", "issues_flagged": True, "checklist_complete": False},
    {"case_id": "C-102", "cnic": "34101-7654321-2", "status": "Complete", "inspector": "Ali", "issues_flagged": False, "checklist_complete": True},
    {"case_id": "C-103", "cnic": "34101-1112223-3", "status": "Pending", "inspector": "Khan", "issues_flagged": False, "checklist_complete": False},
    {"case_id": "C-104", "cnic": "34101-4445556-4", "status": "Needs Revisit", "inspector": "Saira", "issues_flagged": True, "checklist_complete": False},
    {"case_id": "C-105", "cnic": "34101-7778889-5", "status": "Complete", "inspector": "Ali", "issues_flagged": False, "checklist_complete": True},
]

# --- Step 2: Tool functions that search this mock dataset ---

def search_by_cnic(cnic: str):
    for case in mock_cases:
        if case["cnic"] == cnic:
            return case
    return "No case found for that CNIC"

def filter_by_status(status: str):
    results = [c for c in mock_cases if c["status"].lower() == status.lower()]
    return results if results else "No cases with that status"

def filter_by_inspector(inspector: str):
    results = [c for c in mock_cases if c["inspector"].lower() == inspector.lower()]
    return results if results else "No cases for that inspector"


available_functions = {
    'search_by_cnic': search_by_cnic,
    'filter_by_status': filter_by_status,
    'filter_by_inspector': filter_by_inspector,
}

print("Test 1:", search_by_cnic("34101-1234567-1"))
print("Test 2:", filter_by_status("Pending"))
print("Test 3:", filter_by_inspector("Khan"))

# --- Step 3: Tool definitions for the model ---

tools = [
    {
        'type': 'function',
        'function': {
            'name': 'search_by_cnic',
            'description': 'Look up a case by exact CNIC number',
            'parameters': {
                'type': 'object',
                'properties': {
                    'cnic': {'type': 'string', 'description': 'CNIC in format 00000-0000000-0'}
                },
                'required': ['cnic']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'filter_by_status',
            'description': 'Find all cases with a given status, e.g. Pending, Complete, Needs Revisit',
            'parameters': {
                'type': 'object',
                'properties': {
                    'status': {'type': 'string'}
                },
                'required': ['status']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'filter_by_inspector',
            'description': 'Find all cases assigned to a given inspector',
            'parameters': {
                'type': 'object',
                'properties': {
                    'inspector': {'type': 'string'}
                },
                'required': ['inspector']
            }
        }
    }
]


# --- Step 4: The assistant function ---

def ask(question: str):
    messages = [
        {'role': 'system', 'content': 'You are an assistant for field inspection case data. Use the available tools to answer questions accurately. Be concise.'},
        {'role': 'user', 'content': question}
    ]

    response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
    model_message = response['message']

    if model_message.tool_calls:
        messages.append(model_message)

        for tool_call in model_message.tool_calls:
            func_name = tool_call.function.name
            func_args = tool_call.function.arguments
            func = available_functions.get(func_name)

            try:
                result = func(**func_args) if func else "Unknown tool"
            except Exception as e:
                result = f"Tool error: {e}"

            print(f"[Called {func_name}({func_args})]")

            messages.append({
                'role': 'tool',
                'content': str(result),
                'tool_name': func_name
            })

        final_response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
        print("Answer:", final_response['message']['content'])
    else:
        print("Answer:", model_message['content'])


# --- Step 5: Try it out ---

ask("What's the status of CNIC 34101-1234567-1?")
print("---")
ask("Show me all pending cases")
print("---")
ask("Which cases are assigned to Khan?")