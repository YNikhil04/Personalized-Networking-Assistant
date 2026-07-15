import pytest
from httpx import AsyncClient
from backend.app.main import app

# Ensure FastAPI is run using async testing tools
@pytest.mark.asyncio
async def test_analyze_event():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/analyze-event", json={
            "description": "This is a general summit on artificial intelligence, software developments, and startup design methodologies."
        })
    assert response.status_code == 200
    assert "themes" in response.json()
    assert isinstance(response.json()["themes"], list)

@pytest.mark.asyncio
async def test_generate_conversation():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/generate-conversation", json={
            "description": "Annual cloud development and system engineering convention",
            "interests": ["database replication", "rust programming"]
        })
    assert response.status_code == 200
    res_data = response.json()
    assert "session_id" in res_data
    assert "prompts" in res_data
    assert len(res_data["prompts"]) > 0

@pytest.mark.asyncio
async def test_fact_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/fact-check", json={"term": "Python (programming language)"})
    assert response.status_code == 200
    res_data = response.json()
    assert "verified" in res_data
    if res_data["verified"]:
        assert "url" in res_data
        assert "http" in res_data["url"]