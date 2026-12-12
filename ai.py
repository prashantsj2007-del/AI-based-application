import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

def analyze_resume(resume_text, user_goal):
  prompt = f"""
You are a senior software engineer and hiring manager. 

Evaluate the resume based on the user's goal.

User's goal : {user_goal}

STRICT RULES:
1.Extract only relevent skills for this goal.
2.Remove irrelevent tools[e.g. excel for backend, etc]
3.Identify real gaps.
4.Generate roadmap only for missing fields.
5.Make output different based on goal

return only jason:
{{
"skills" : [],
"missing_skills" : [],
"roadmap" : [],
"interview_questions" : []
}}
resume:{resume_text}

"""
  try:
    response = client.models.generate_content(
      model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction="You are a strict hiring manager. Return only valid JSON.",
                temperature=0.3,
                response_mime_type="application/json",
            ),
    )

    content = (response.text or "").strip()

    start = content.find("{")
    end=content.rfind("}")+1

    return json.loads(content[start:end])

  except Exception as e:
    return {
      "skills":[],
      "missing_skills":[],
      "roadmap":[],
      "interview_questions":[],
      "error":str(e)
    }