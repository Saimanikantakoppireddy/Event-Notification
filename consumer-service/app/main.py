import pika
import json
import sys
import os

def callback(ch, method, properties, body):
    try:
        data = json.loads(body)
        if data["type"] == "email":
            print(f"Simulating email to {data['recipient']} with content {data['payload']}")
        elif data["type"] == "sms":
            print(f"Simulating SMS to {data['recipient']} with content {data['payload']}")
        else:
            print(f"Unknown notification type: {data['type']}")
            
        # Acknowledge the message
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"Error processing message: {e}")
        # Depending on logic, might want to nack or reject, but for now just print error

def main():
    print("Connecting to RabbitMQ...")
    # Retry logic or wait-for-it is handled by docker healthcheck usually, but good to be aware
    # The user logic just starts it.
    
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

    channel.basic_consume(queue=queue_name, on_message_callback=callback)

    print(f"Waiting for messages in {queue_name}...")
    channel.start_consuming()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Interrupted")
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
