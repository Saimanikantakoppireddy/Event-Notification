from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
import pika
import json
import os

app = FastAPI()

class Notification(BaseModel):
    type: str
    recipient: str
    payload: dict

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/notifications/send")
def send_notification(data: Notification):
    if data.type not in ["email", "sms"]:
        raise HTTPException(status_code=400, detail="Invalid type")

    try:
        # Get config from env
        rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")
        rabbitmq_port = int(os.getenv("RABBITMQ_PORT", "5672"))
        rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")
        rabbitmq_pass = os.getenv("RABBITMQ_PASS", "guest")
        queue_name = os.getenv("QUEUE_NAME", "notification_queue")

        credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=rabbitmq_host,
                port=rabbitmq_port,
                credentials=credentials
            )
        )
        channel = connection.channel()
        channel.queue_declare(queue=queue_name, durable=True)

        channel.basic_publish(
            exchange="",
            routing_key=queue_name,
            body=json.dumps(data.dict()),
            properties=pika.BasicProperties(delivery_mode=2),
        )

        connection.close()
    except Exception as e:
        # In a real app we'd want better error handling/logging
        print(f"Error publishing message: {e}")
        raise HTTPException(status_code=500, detail="Failed to queue notification")

    return {"message": "Notification queued"}
