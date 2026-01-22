import pytest
import json
from unittest.mock import MagicMock
from app.main import callback

def test_callback_email():
    mock_ch = MagicMock()
    mock_method = MagicMock()
    mock_properties = MagicMock()
    
    body = json.dumps({
        "type": "email",
        "recipient": "test@example.com",
        "payload": {"subject": "Test"}
    }).encode()
    
    callback(mock_ch, mock_method, mock_properties, body)
    
    # Verify ack
    mock_ch.basic_ack.assert_called_once_with(delivery_tag=mock_method.delivery_tag)

def test_callback_sms():
    mock_ch = MagicMock()
    mock_method = MagicMock()
    mock_properties = MagicMock()
    
    body = json.dumps({
        "type": "sms",
        "recipient": "123456",
        "payload": {"text": "Test"}
    }).encode()
    
    callback(mock_ch, mock_method, mock_properties, body)
    
    mock_ch.basic_ack.assert_called_once()

def test_callback_unknown():
    mock_ch = MagicMock()
    mock_method = MagicMock()
    
    body = json.dumps({
        "type": "fax",
        "recipient": "123",
        "payload": {}
    }).encode()
    
    callback(mock_ch, mock_method, None, body)
    mock_ch.basic_ack.assert_called_once()
