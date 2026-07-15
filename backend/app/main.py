import os
import json
import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .event_analyzer import EventAnalyzer
from .topic_generator import ConversationGenerator
from .fact_checker import FactChecker

app = FastAPI(title="Personalized Networking Assistant Backend", version="1.0.0")

# Setup Data Directories and JSON bases
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)

HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.json")

# Lazy initialize core modules
analyzer = EventAnalyzer()
generator = ConversationGenerator()
checker = FactChecker()

# Pydantic Schemas for Validation
class EventInput(BaseModel):
    description: str = Field(..., min_length=10, description="The textual description of the networking event.")
    candidate_labels: list[str] | None = None

class ConversationRequest(BaseModel):
    description: str = Field(..., min_length=10)
    interests: list[str] = Field(..., min_items=1)

class FactCheckRequest(BaseModel):
    term: str = Field(..., min_length=2)

class FeedbackInput(BaseModel):
    session_id: str
    prompt_selected: str
    is_positive: bool

# Helper Persistence utilities
def append_to_json_file(filepath: str, data: dict):
    existing_data = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r") as f:
                existing_data = json.load(f)
        except json.JSONDecodeError:
            pass
    existing_data.append(data)
    with open(filepath, "w") as f:
        json.dump(existing_data, f, indent=4)

def read_json_file(filepath: str) -> list:
    if os.path.exists(filepath):
        try:
            with open(filepath, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

# Endpoints
@app.post("/analyze-event")
def analyze_event(payload: EventInput):
    themes = analyzer.extract_themes(payload.description, payload.candidate_labels)
    return {"themes": themes}

@app.post("/generate-conversation")
def generate_conversation(payload: ConversationRequest):
    # 1. Classify themes
    themes = analyzer.extract_themes(payload.description)
    # 2. Generate starters
    starters = generator.generate_starters(themes, payload.interests)
    
    session_id = str(uuid.uuid4())
    record = {
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat(),
        "event_description": payload.description,
        "interests": payload.interests,
        "themes": themes,
        "prompts": starters
    }
    
    # Save to history file
    append_to_json_file(HISTORY_FILE, record)
    
    return record

@app.post("/fact-check")
def fact_check(payload: FactCheckRequest):
    result = checker.verify_term(payload.term)
    return result

@app.post("/feedback")
def submit_feedback(payload: FeedbackInput):
    record = {
        "timestamp": datetime.utcnow().isoformat(),
        "session_id": payload.session_id,
        "prompt": payload.prompt_selected,
        "is_positive": payload.is_positive
    }
    append_to_json_file(FEEDBACK_FILE, record)
    return {"status": "success", "message": "Feedback submitted successfully."}

@app.get("/history")
def get_history():
    return read_json_file(HISTORY_FILE)

@app.get("/feedback")
def get_feedback():
    return read_json_file(FEEDBACK_FILE)