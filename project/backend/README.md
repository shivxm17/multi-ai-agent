# Multi-Agent Productivity Assistant

A robust, AI-driven backend API system built in Python, integrating multiple specialized AI agents under a coordinated framework. This project effectively orchestrates tasks, schedules calendar events, and takes notes utilizing an OpenAI-powered LLM with explicit function calling.

## Features
- **FastAPI-powered REST API** handling requests synchronously.
- **SQLAlchemy (SQLite)** for structured persistence.
- **Agent Orchestration**:
  - `CoordinatorAgent`: Analyzes natural language input and routes it based on domain specificity.
  - `WorkflowAgent`: For multi-step cross-domain instructions like "Prepare for exam on Monday".
  - `TaskAgent`: For discrete Task operations.
  - `CalendarAgent`: For discrete Scheduling operations.
  - `NotesAgent`: For discrete Note-taking.

## Installation & Setup

1. **Clone & Environment Setup**:
   ```bash
   cd multi-agent-assistant
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**:
   Create a `.env` file in the root directory OR export the key:
   ```bash
   OPENAI_API_KEY="your-openai-api-key"
   ```

3. **Run the Application**:
   Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```

## Usage Examples

The API runs on `http://127.0.0.1:8000`. You can explore the GUI documentation explicitly at `http://127.0.0.1:8000/docs`.

### Using the Intelligent Assistant

You can send natural language requests to the unified `/assistant` endpoint.

```bash
curl -X POST "http://127.0.0.1:8000/assistant" \
     -H "Content-Type: application/json" \
     -d '{"query": "I have an AI exam on Monday. Please create tasks for studying, schedule a reminder, and note down that the syllabus includes Neural Networks."}'
```
The Coordinator Agent will delegate this multi-intent query to the Workflow Agent, which iteratively delegates explicit commands to the Task, Calendar, and Notes Sub-Agents.

### Direct Endpoints

**Get Tasks**
```bash
curl -X GET "http://127.0.0.1:8000/tasks"
```
**Post Note explicitly**
```bash
curl -X POST "http://127.0.0.1:8000/notes" \
     -H "Content-Type: application/json" \
     -d '{"title":"Idea", "content":"Buy milk"}'
```
