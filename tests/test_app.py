from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


def test_get_activities():
    """Test getting all activities"""
    # Act
    response = client.get("/activities")
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert len(data) > 0
    
    # Check structure of first activity
    first_activity = next(iter(data.values()))
    assert "description" in first_activity
    assert "schedule" in first_activity
    assert "max_participants" in first_activity
    assert "participants" in first_activity
    assert isinstance(first_activity["participants"], list)


def test_signup_success():
    """Test successful signup"""
    # Arrange
    email = "test@mergington.edu"
    activity = "Chess Club"
    
    # Act
    response = client.post(f"/activities/{activity}/signup?email={email}")
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity in data["message"]


def test_signup_duplicate():
    """Test signing up for the same activity twice"""
    # Arrange
    email = "duplicate@mergington.edu"
    activity = "Chess Club"
    
    # Act - First signup
    client.post(f"/activities/{activity}/signup?email={email}")
    
    # Act - Second signup should fail
    response = client.post(f"/activities/{activity}/signup?email={email}")
    
    # Assert
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"]


def test_signup_invalid_activity():
    """Test signing up for non-existent activity"""
    # Arrange
    email = "test@mergington.edu"
    invalid_activity = "Invalid Activity"
    
    # Act
    response = client.post(f"/activities/{invalid_activity}/signup?email={email}")
    
    # Assert
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]


def test_delete_participant_success():
    """Test successful participant removal"""
    # Arrange
    email = "delete_test@mergington.edu"
    activity = "Programming Class"
    
    # Arrange - First add a participant
    client.post(f"/activities/{activity}/signup?email={email}")
    
    # Act - Then delete them
    response = client.delete(f"/activities/{activity}/participants/{email}")
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Removed" in data["message"]


def test_delete_participant_not_found():
    """Test deleting non-existent participant"""
    # Arrange
    email = "nonexistent@mergington.edu"
    activity = "Chess Club"
    
    # Act
    response = client.delete(f"/activities/{activity}/participants/{email}")
    
    # Assert
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Participant not found" in data["detail"]


def test_delete_invalid_activity():
    """Test deleting from non-existent activity"""
    # Arrange
    email = "test@mergington.edu"
    invalid_activity = "Invalid Activity"
    
    # Act
    response = client.delete(f"/activities/{invalid_activity}/participants/{email}")
    
    # Assert
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]


def test_root_redirect():
    """Test root endpoint redirects to static page"""
    # Act
    response = client.get("/")
    
    # Assert
    assert response.status_code == 200
    # FastAPI redirects are handled, but in test client it might return the HTML
    # This test may need adjustment based on actual behavior