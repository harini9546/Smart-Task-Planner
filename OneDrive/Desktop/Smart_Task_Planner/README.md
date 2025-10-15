# Smart Task Planner

An AI-powered application that breaks down high-level project goals into detailed, actionable tasks with estimated timelines and dependencies. Built using FastAPI for the backend and a simple HTML/JavaScript frontend, it leverages OpenAI’s GPT-4o-mini model for intelligent task planning.

---

## Features

- Input natural language project goals (e.g., "Launch a product in 2 weeks").
- AI-generated task breakdown including:
  - Task ID, name, duration (days).
  - Dependencies between tasks.
  - Start and end days for each task.
- User-friendly frontend showing task plans in a clear table.
- Backend REST API with FastAPI and OpenAI GPT-4o-mini model.
- CORS-enabled backend for smooth frontend-backend communication.

---

## Tech Stack

- Python 3.9+
- FastAPI (Backend API framework)
- Uvicorn (ASGI server)
- OpenAI API (GPT-4o-mini model)
- Python Dotenv (environment variables)
- Simple HTML + vanilla JavaScript frontend

---

## Getting Started

### Prerequisites

- Python 3.9 or higher installed.
- OpenAI API key. Get it from [OpenAI platform](https://platform.openai.com/account/api-keys).
- Basic knowledge of running Python scripts and web servers.

### Setup Instructions

1. **Clone this repository**

   ```bash
   git clone <your-repo-url>
   cd smart-task-planner/backend
   ```

2. **Create and activate a Python virtual environment**

   ```bash
   python3 -m venv venv
   source venv/bin/activate      # macOS/Linux
   venv\Scripts\activate.bat     # Windows
   ```

3. **Install backend dependencies**

   ```bash
   pip install fastapi uvicorn python-dotenv openai pydantic
   ```

4. **Configure environment variables**

   Create a `.env` file inside the `backend` folder with your OpenAI API key:

   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   ```

5. **Run the backend API server**

   ```bash
   uvicorn main:app --reload
   ```

   The API will be available at `http://127.0.0.1:8000`.

---

## Backend Code (main.py)

```python
import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI(title="Smart Task Planner API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GoalInput(BaseModel):
    goal: str

class Task(BaseModel):
    id: int
    name: str
    duration_days: int
    depends_on: List[int]
    start_day: int
    end_day: int

class TaskPlan(BaseModel):
    goal: str
    timeline: Optional[str]
    tasks: List[Task]
    error: Optional[str] = None

def generate_task_plan(goal: str) -> dict:
    prompt = f\"\"\"
You are an expert project manager AI. Break down the following goal into actionable tasks in JSON format with:
- id
- task name
- duration_days
- depends_on task IDs
- start_day and end_day

Goal:
{goal}

Output only the JSON.
\"\"\"

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        raw_content = response.choices[0].message.content

        if raw_content.strip().startswith("```"):
            raw_content = raw_content.strip().split("```")[1]

        plan = json.loads(raw_content)
        return plan

    except Exception as e:
        return {"error": f"LLM or parsing error: {str(e)}",
                "raw_output": raw_content if 'raw_content' in locals() else ""}

@app.post("/generate_plan", response_model=TaskPlan)
async def generate_plan(input: GoalInput):
    plan = generate_task_plan(input.goal)

    if "error" in plan and plan["error"]:
        raise HTTPException(status_code=500, detail=plan["error"])

    try:
        validated_plan = TaskPlan.parse_obj(plan)
        return validated_plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")
```

---

## Frontend Code (index.html)

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Smart Task Planner</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 700px; margin: auto; padding: 20px; }
    h1 { text-align: center; color: #2c3e50; }
    form { display: flex; margin-bottom: 20px; }
    input[type="text"] { flex: 1; padding: 10px; font-size: 1rem; }
    button { padding: 10px 15px; font-size: 1rem; background: #2980b9; color: white; border: none; cursor: pointer; }
    button:disabled { background: #95a5a6; cursor: not-allowed; }
    table { border-collapse: collapse; width: 100%; margin-top: 20px; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: center; }
    th { background-color: #2980b9; color: white; }
    #error { color: red; text-align: center; margin-top: 10px; }
  </style>
</head>
<body>

  <h1>Smart Task Planner</h1>

  <form id="goalForm">
    <input type="text" id="goalInput" placeholder="Enter your project goal (e.g., Launch product in 2 weeks)" required />
    <button type="submit" id="submitBtn">Generate Plan</button>
  </form>

  <div id="error"></div>

  <table id="taskTable" style="display:none;">
    <thead>
      <tr>
        <th>ID</th><th>Task Name</th><th>Duration (days)</th><th>Depends On (IDs)</th><th>Start Day</th><th>End Day</th>
      </tr>
    </thead>
    <tbody></tbody>
  </table>

  <script>
    const form = document.getElementById('goalForm');
    const goalInput = document.getElementById('goalInput');
    const submitBtn = document.getElementById('submitBtn');
    const errorDiv = document.getElementById('error');
    const taskTable = document.getElementById('taskTable');
    const taskBody = taskTable.querySelector('tbody');

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      errorDiv.textContent = '';
      taskBody.innerHTML = '';
      taskTable.style.display = 'none';

      const goal = goalInput.value.trim();
      if (!goal) {
        errorDiv.textContent = 'Please enter a valid project goal.';
        return;
      }

      submitBtn.disabled = true;
      submitBtn.textContent = 'Generating...';

      try {
        const response = await fetch('http://127.0.0.1:8000/generate_plan', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({goal})
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || 'Server error');
        }

        const data = await response.json();

        if (data.error) {
          errorDiv.textContent = 'Error: ' + data.error;
          return;
        }

        if (!data.tasks || data.tasks.length === 0) {
          errorDiv.textContent = 'No tasks found in the plan.';
          return;
        }

        data.tasks.forEach(task => {
          const tr = document.createElement('tr');
          tr.innerHTML = `
            <td>${task.id}</td>
            <td>${task.name}</td>
            <td>${task.duration_days}</td>
            <td>${task.depends_on.length ? task.depends_on.join(', ') : '-'}</td>
            <td>${task.start_day}</td>
            <td>${task.end_day}</td>`;
          taskBody.appendChild(tr);
        });

        taskTable.style.display = 'table';

      } catch (err) {
        errorDiv.textContent = 'Error: ' + err.message;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Generate Plan';
      }
    });
  </script>

</body>
</html>
```

---

## API Endpoint

### POST `/generate_plan`

- Request body: `{ "goal": "Your project goal here" }`
- Response: JSON with task breakdown including IDs, names, durations, dependencies, and timings.

---

## Troubleshooting

- Ensure backend server is running on `http://127.0.0.1:8000`.
- If you get CORS errors or “Failed to fetch”, serve frontend files via a simple HTTP server:

  ```bash
  cd frontend
  python3 -m http.server 8001
  ```

  Then open `http://localhost:8001/index.html`

- Verify your OpenAI API key is valid and `.env` file is correctly configured.

---

## Demo Video

Include your demo video link here showing:

- Backend server startup.
- Frontend usage.
- Sample goal submission.
- Resulting task plan output.

---

## License

Specify license details here.

---

## Contact

Your Name – your.email@example.com  
GitHub: https://github.com/yourusername/smart-task-planner
