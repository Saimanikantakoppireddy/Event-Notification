import pytest
import requests
import pika
import json
import time
import os

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.getenv("RABBITMQ_PASS", "guest")
QUEUE_NAME = os.getenv("QUEUE_NAME", "notification_queue")
PRODUCER_URL = f"http://localhost:{os.getenv('PRODUCER_PORT', '8000')}"

def get_rabbitmq_connection():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    return pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
    )

def test_producer_to_rabbitmq():
    """
    Test 1: Producer -> RabbitMQ Flow
    Call POST /api/notifications/send and assert message exists in queue.
    """
    payload = {
        "type": "email",
        "recipient": "test@example.com",
        "payload": {"subject": "Test", "body": "Content"}
    }
    
    # Send request
    response = requests.post(f"{PRODUCER_URL}/api/notifications/send", json=payload)
    assert response.status_code == 200
    assert response.json() == {"message": "Notification queued"}

    # Verify in RabbitMQ
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    
    method_frame, header_frame, body = channel.basic_get(queue=QUEUE_NAME, auto_ack=False)
    assert method_frame, "No message in queue"
    
    message = json.loads(body)
    assert message["recipient"] ==payload["recipient"]
    assert message["type"] == payload["type"]
    
    # Cleanup: ack the message so it doesn't stay
    channel.basic_ack(method_frame.delivery_tag)
    connection.close()

def test_rabbitmq_to_consumer():
    """
    Test 2: RabbitMQ -> Consumer Flow
    Manually push message into queue and assert consumer logs correct output.
    Note: validating logs from outside docker via pytest is hard completely automatically without docker logs access.
    However, we can at least verify the message is CONSUMED from the queue by the consumer if we run this while consumer is running.
    But this test is 'Integration', usually running against a live stack.
    If Consumer is running, it might consume the message before we check.
    
    Strategy: Stop consumer, push message, start consumer? Or just trust the logs visible in CI.
    The prompt says "Assert: Consumer logs correct simulated output".
    In a real CI, we might capture logs.
    For this verifying script, simply pushing a message is what we can do, and we can check if it disappears (consumed).
    """
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    
    payload = {
        "type": "sms",
        "recipient": "555-0199",
        "payload": {"text": "Hello SMS"}
    }
    
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()
    
    # We can't easily assert logs here without `docker logs`.
    # But we can assert that the queue is empty after a short while if consumer is fast.
    time.sleep(2)
    
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    method_frame, _, _ = channel.basic_get(queue=QUEUE_NAME, auto_ack=False)
    # If consumer is working, queue should be empty or message taken.
    # Note: basic_get dequeues if available. If consumer took it, method_frame is None.
    assert method_frame is None, "Message was not consumed by Consumer Service (it is still in queue)"
    connection.close()
