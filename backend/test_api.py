from fastapi.testclient import TestClient
from main import app
import pytest

# Create test client
client = TestClient(app)

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_get_questions():
    """Test getting all questions"""
    response = client.get("/questions/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0

def test_get_question_by_id():
    """Test getting a question by ID"""
    response = client.get("/questions/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1

def test_get_nonexistent_question():
    """Test getting a nonexistent question"""
    response = client.get("/questions/999")
    assert response.status_code == 404

def test_search_questions():
    """Test searching questions"""
    response = client.get("/questions/search?q=sum")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_user_progress():
    """Test getting user progress"""
    response = client.get("/users/progress?user_id=sample-user-001")
    assert response.status_code == 200
    assert response.json()["success"] == True

# Skip AI tests in CI environment
@pytest.mark.skipif("CI" in os.environ, reason="Skipping AI tests in CI")
def test_analyze_code():
    """Test code analysis endpoint"""
    response = client.post(
        "/ai/analyze-code",
        json={
            "code": "def sum_numbers(a, b):\n    return a + b",
            "language": "python",
            "question_id": 1
        }
    )
    assert response.status_code == 200
    assert response.json()["success"] == True
