import ollama

# --- Real Python functions (the "tools") ---

def calculator(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}})  # restricted eval, safe for simple math
        return str(result)
    except Exception as e:
        return f"Error: {e}"

def convert_units(value, from_unit: str, to_unit: str) -> str:
    value = float(value)  # force it to be a number, even if model sent a string
    conversions = {
        ('km', 'miles'): 0.621371,
        ('miles', 'km'): 1.60934,
        ('kg', 'lbs'): 2.20462,
        ('lbs', 'kg'): 0.453592,
    }
    factor = conversions.get((from_unit, to_unit))
    if factor is None:
        return "Unsupported conversion"
    return f"{value * factor:.2f} {to_unit}"

def lookup_case(case_id: str) -> str:
    # Fake mock data, shaped like ACAG case records
    mock_cases = {
        "C-101": {"status": "Pending", "inspector": "Khan", "issues_flagged": True},
        "C-102": {"status": "Complete", "inspector": "Ali", "issues_flagged": False},
    }
    case = mock_cases.get(case_id)
    if case:
        return str(case)
    return "Case not found"


# --- Tool definitions (so the model knows these exist) ---

tools = [
    {
        'type': 'function',
        'function': {
            'name': 'calculator',
            'description': 'Evaluate a basic math expression, e.g. "12 * 7"',
            'parameters': {
                'type': 'object',
                'properties': {
                    'expression': {'type': 'string', 'description': 'A math expression to evaluate'}
                },
                'required': ['expression']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'convert_units',
            'description': 'Convert a value between units (km/miles, kg/lbs)',
            'parameters': {
                'type': 'object',
                'properties': {
                    'value': {'type': 'number'},
                    'from_unit': {'type': 'string', 'description': 'e.g. km, miles, kg, lbs'},
                    'to_unit': {'type': 'string', 'description': 'e.g. km, miles, kg, lbs'}
                },
                'required': ['value', 'from_unit', 'to_unit']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'lookup_case',
            'description': 'Look up an inspection case by its case ID',
            'parameters': {
                'type': 'object',
                'properties': {
                    'case_id': {'type': 'string', 'description': 'The case ID, e.g. C-101'}
                },
                'required': ['case_id']
            }
        }
    }
]

# Maps tool name -> actual Python function to call
available_functions = {
    'calculator': calculator,
    'convert_units': convert_units,
    'lookup_case': lookup_case
}


def ask(question: str):
    messages = [{'role': 'user', 'content': question}]

    response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
    model_message = response['message']

    if model_message.tool_calls:
        messages.append(model_message)

        # Handle ALL tool calls the model requested (could be more than one)
        for tool_call in model_message.tool_calls:
            func_name = tool_call.function.name
            func_args = tool_call.function.arguments
            func = available_functions.get(func_name)

            if func:
                try:
                    result = func(**func_args)
                except Exception as e:
                    result = f"Tool error: {e}"
            else:
                result = "Unknown tool"

            print(f"Called {func_name}({func_args}) -> {result}")

            messages.append({
                'role': 'tool',
                'content': str(result),
                'tool_name': func_name
            })

        final_response = ollama.chat(model='llama3.2', messages=messages, tools=tools)
        print("Answer:", final_response['message']['content'])
    else:
        print("Answer:", model_message['content'])


# Try different questions to see the model pick different tools
ask("What is 245 * 18?")
print("---")
ask("Convert 10 km to miles")
print("---")
ask("What's the status of case C-101?")