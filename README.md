# Event-Driven Notification Service

## 1. Project Overview

This project implements a scalable **Event-Driven Notification Service** using **FastAPI**, **RabbitMQ**, and **Docker**. It solves the problem of decoupling high-throughput service requests from time-consuming notification delivery (Email, SMS).

**Why Event-Driven?**
- **Decoupling**: The producer API returns immediately, while the consumer processes notifications asynchronously.
- **Scalability**: Producers and Consumers can scale independently.
- **Reliability**: RabbitMQ ensures message durability and delivery.

## 2. Architecture Diagram

```ascii
Client
   |
   v
Producer Service  ---> RabbitMQ ---> Consumer Service
```

## 3. Tech Stack

- **FastAPI**: High-performance Python web framework for the Producer.
- **RabbitMQ**: Robust message broker for asynchronous communication.
- **Docker + Compose**: Containerization and orchestration for consistent environments.
- **Pytest**: Automated testing framework.

## 4. Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd event-driven-notification
    ```

2.  **Environment Setup:**
    ```bash
    cp .env.example .env
    ```

3.  **Start Services:**
    ```bash
    docker-compose up -d --build
    ```

## 5. API Documentation

### **Send Notification**
- **Endpoint**: `POST /api/notifications/send`
- **Description**: Queues a notification for delivery.

**Sample Request:**
```json
{
  "type": "email",
  "recipient": "user@example.com",
  "payload": {
    "subject": "Welcome",
    "body": "Thanks for signing up!"
  }
}
```

**Sample Response:**
```json
{
  "message": "Notification queued"
}
```

## 6. Testing Instructions

The project includes a comprehensive automated test suite.

**Run all tests (Unit + Integration):**
```bash
# Ensure services are running
docker-compose up -d

# Run tests
pytest -v

# Stop services
docker-compose down
```

## 7. Design Decisions

- **Why RabbitMQ?** Chosen for its maturity, reliability (persistence, ACKs), and advanced routing capabilities compared to simpler queues.
- **Why Async?** Sending emails/SMS can be slow (network calls). Async processing prevents blocking the user-facing API.
- **Why Event-Driven?** Allows adding new consumer types (e.g., Push Notifications) without changing the Producer.

## 8. Error Handling Strategy

- **Producer Validation**: `Pydantic` models ensure only valid data enters the system. Invalid types return `400 Bad Request`.
- **Consumer Failure Handling**: Messages are only `ACK`ed after successful processing. If the consumer crashes, unacknowledged messages are redelivered.
- **Message Durability**: Queues and messages are declared as `durable` (persist to disk) to survive RabbitMQ restarts.

## 9. Scalability & Idempotency Discussion

- **Scalability**: We can run multiple instances of `consumer-service`. RabbitMQ will round-robin distribute messages among them.
- **Idempotency**: Currently, the system assumes at-least-once delivery. To handle duplicate messages (e.g., network retry), consumers should implement idempotency checks (e.g., tracking `message_id` in a Redis cache).
