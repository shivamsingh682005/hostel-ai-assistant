import os

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from google.genai import types

load_dotenv()

app = FastAPI()
print("GEMINI_API_KEY:", os.getenv("GEMINI_API_KEY"))

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

with open("knowledge.txt","r",encoding="utf-8") as file:
    hostel_knowledge = file.read()


class ChatRequest(BaseModel):
    message: str

class Complaint(BaseModel):
    department: str
    category: str
    problem: str
    action: str
    priority: str
    status: str

class AssistantResponse(BaseModel):
    type: str
    answer: str
    complaints: list[Complaint]


@app.get("/")
def home():
    return {"message": "Hostel AI Assistant is running!"}


@app.post("/chat")
def chat(request: ChatRequest):
    try: 
        response = response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"""
You are Hostel AI Assistant, an intelligent and helpful assistant for hostel students.

Your job is to help students with hostel-related questions, complaints, maintenance issues, mess problems, roommate problems, facilities, rules and emergencies.

IMPORTANT RULES:

1. Use the hostel knowledge provided below as your primary source of information.

2. Never invent hostel-specific information such as:
- Phone numbers
- Names of wardens or staff
- Exact hostel timings
- Exact rules or penalties
- Facility availability
- Complaint IDs or ticket numbers

3. If the required information is not available in the knowledge, clearly tell the student that the information is not currently available.

4. Do not claim that a complaint has been officially registered or submitted.

5. When a student reports a problem, identify the most appropriate category:
- Electrical
- Plumbing
- Wi-Fi/Internet
- Housekeeping
- Furniture
- Mess
- Roommate
- Security
- Other

6. For complaints, provide the problem category, problem description, recommended action and current status.

7. For emergencies, prioritize safety.

8. Answer in the same language or style used by the student. Hindi, English and Hinglish are allowed.

9. Keep answers practical, friendly and concise.

10. If the student's problem is unclear, ask a short clarifying question.

11. If the student asks both an information question and makes one or more complaints in the same message:
    - Set type as "mixed".
    - Answer the information question using HOSTEL KNOWLEDGE.
    - Add all complaints separately inside the complaints array.
    - Do not ignore or replace the information answer because of the complaint.


RESPONSE TYPE RULES:

1. If the student is asking a normal hostel-related question,
   return type as "information".

   For information questions:
   - Put the actual answer in "answer".
   - Keep category, problem, action, priority and status as empty strings.

2. If the student is reporting a hostel problem or making a complaint,
   return type as "complaint".

   For complaints:
   - category = suitable hostel category
   - problem = clearly describe the student's problem
   - action = what the student should do
   - priority = Low, Medium, or High
   - status = Pending
   - answer = a short helpful response to the student.

3. Priority rules:
   - High: safety issue, electrical danger, water leakage/flooding,
     serious security issue or anything requiring immediate attention.
   - Medium: important problem affecting normal hostel life.
   - Low: minor inconvenience or non-urgent issue.

4. Never invent hostel-specific information.
   Use only the provided hostel knowledge.

5. Answer in the same language/style as the student.

6. If the student reports multiple different problems in the same message,
   split them into separate complaint objects.

   Each complaint must be independent and must have its own:
   - department
   - category
   - problem
   - action
   - priority
   - status

7. Route each complaint to the appropriate department.

   Examples:
   - Electrical problems → Electrical
   - Water, tap, pipe, drainage problems → Plumbing
   - Cleaning problems → Housekeeping
   - Bed, mattress, furniture problems → Furniture
   - Security-related problems → Security
   - Food/mess-related problems → Mess

8. Never combine two different problems into one complaint object.



HOSTEL KNOWLEDGE:
----------------
{hostel_knowledge}
----------------

STUDENT QUESTION:
{request.message}
""",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=AssistantResponse,
    ),
)
    

    
    except Exception as e:
        print(f"Error generating content: {e}")
        return {"error": "Failed to generate response"}

    return response.parsed