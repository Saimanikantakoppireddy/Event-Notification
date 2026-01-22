from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import MagicMock, patch

client = TestClient(app)

@patch("app.main.pika.BlockingConnection")
def test_send_notification_email(mock_connection):
    mock_channel = MagicMock()
    mock_connection.return_value.channel.return_value = mock_channel
    
    response = client.post(
        "/api/notifications/send",
        json={
            "type": "email",
            "recipient": "test@example.com",
            "payload": {"subject": "Hi", "body": "Hello"}
        }
    )
    
    assert response.status_code == 200
    assert response.json() == {"message": "Notification queued"}
    
    # Verify queue declared and published
    mock_channel.queue_declare.assert_called()
    mock_channel.basic_publish.assert_called()

def test_invalid_type():
    response = client.post(
        "/api/notifications/send",
        json={"type": "fax", "recipient": "123", "payload": {}}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid type"}

