import ollama
import json
import re
from pydantic import BaseModel
from typing import Optional

class InspectionNote(BaseModel):
    case_id: Optional[str]
    status: Optional[str]
    issues_flagged: bool
    notes_summary: str

def extract_json_block(text):
    # Pull out just the {...} part, ignoring any text/markdown around it
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return match.group(0)
    return text
def extract_inspection_data(raw_note: str):
    response = ollama.chat(
        model='llama3.2',
        messages=[
            {
                'role': 'user',
                'content': f'''Extract structured data from this field inspection note.

Return ONLY a raw JSON object, no markdown, no explanation.

Fields:
- case_id: string or null if not mentioned
- status: one of "Complete", "Pending", "Missing Documents", "Needs Revisit"
- issues_flagged: true if anything is incomplete, missing, or needs follow-up, otherwise false
- notes_summary: a one-sentence summary of the note

Note: "{raw_note}"'''
            }
        ]
    )

    raw_text = response['message']['content']
    cleaned = extract_json_block(raw_text)

    try:
        data = json.loads(cleaned)
        return InspectionNote(**data)
    except (json.JSONDecodeError, ValueError) as e:
        print("Extraction failed:", e)
        print("Raw output:", raw_text)
        return None

note = "Visited site at plot 45, Hafizabad. CNIC verification done, but the document upload for water connection is still missing. Need to revisit next week."

result = extract_inspection_data(note)
if result:
    print(result)