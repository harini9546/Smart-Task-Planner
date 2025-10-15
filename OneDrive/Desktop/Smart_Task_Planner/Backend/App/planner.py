import os
from openai import OpenAI
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Initialize client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_task_plan(goal: str) -> dict:
    prompt = f"""
You are an expert project manager AI. Break down the following goal into actionable tasks in JSON format with:
- id
- task_name
- duration_days
- depends_on (list of task IDs)
- start_day
- end_day

Goal:
{goal}

Output only the JSON.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        # ✅ Correct way to access the model's text output
        raw_content = response.choices[0].message.content.strip()

        # ✅ Handle cases where JSON might be wrapped in triple backticks
        if raw_content.startswith("```"):
            # Extract JSON from between code fences
            parts = raw_content.split("```")
            if len(parts) >= 2:
                raw_content = parts[1].strip()

            # If the JSON block includes a language specifier like ```json
            if raw_content.lower().startswith("json"):
                raw_content = raw_content[4:].strip()

        # ✅ Parse JSON string safely
        plan = json.loads(raw_content)
        return plan

    except Exception as e:
        return {
            "error": f"LLM or parsing error: {str(e)}",
            "raw_output": raw_content if 'raw_content' in locals() else ""
        }
