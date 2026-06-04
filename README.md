# SmartQuery Engine 🤖⚡

An enterprise-grade, asynchronous **Text-to-SQL (NL2SQL)** platform that allows users to query relational databases using natural everyday language. Powered by the **Mistral LLM**, this system translates complex text queries into precise SQL, validates them for security, executes them safely, and returns the results instantly.

The architecture is built using a highly scalable, non-blocking asynchronous pipeline to handle the heavy computation and latency of LLM generations seamlessly.

---

## 🏗️ System Architecture

The pipeline is designed to keep the user experience smooth by offloading long-running heavy tasks (LLM query generation and database fetching) to background workers.


User Question ──> React Frontend ──> FastAPI (Gateway) ──> Redis (Broker) ──> Celery Worker
│
(Mistral LLM Call)
│
Result <── React Frontend <── FastAPI <── Database <── SQL Validation <── Generated SQL


---

## 🛠️ Tech Stack & Key Components

### 1. Frontend: React.js
* **Role:** Interactive Dashboard.
* **Features:** Clean UI for query input, structured data table rendering, execution logging, and real-time status polling (`Pending ⏳` ──> `Processing ⚙️` ──> `Completed ✅`).

### 2. Backend API: FastAPI
* **Role:** High-performance asynchronous API Gateway.
* **Features:** Instantly receives user requests, pushes them into the Redis queue, and immediately returns a unique `task_id` without blocking the main event loop.

### 3. Message Broker: Redis
* **Role:** In-memory key-value store and message broker.
* **Features:** Acts as a bridge between FastAPI and Celery workers, holding task queues and caching query statuses.

### 4. Asynchronous Workers: Celery
* **Role:** Distributed task queue/heavy lifter.
* **Features:** Handles decoupled background tasks safely, including the relatively slow text generation process from the LLM, isolated from the core API layer.

### 5. LLM Layer: Mistral LLM
* **Role:** Core Intelligence.
* **Features:** Generates accurate SQL structures contextually based on the injected database schema and user prompt engineering.

### 6. Security Layer: SQL Validation
* **Role:** Safe Database execution guard.
* **Features:** Sanitizes queries to prevent SQL Injection and checks for destructive operations (like `DROP`, `DELETE`, or `ALTER`) before executing against the actual database.

---

## ⚡ Key Features

* **Natural Language Processing:** Talk to your data without writing a single line of code.
* **Production-Grade Async Pipeline:** Heavy processing is shifted to Celery, keeping the web application lightning fast and unblocked.
* **Schema-Aware Generation:** Feeds metadata schema context dynamically into Mistral for precise joins and column referencing.
* **Comprehensive Validation:** Strict dry-runs to ensure zero database alteration from unauthorized read-queries.

---

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.10+, Node.js, and Redis Server installed.

### 1. Setup Backend (FastAPI + Celery)
```bash
# Navigate to backend folder
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Redis Server (In a separate terminal)
redis-server

# Start Celery Worker (In a separate terminal)
celery -A tasks worker --loglevel=info

# Start FastAPI server
uvicorn main:app --reload



2. Setup Frontend (React)

# Navigate to frontend folder
cd ../frontend

# Install dependencies
npm install

# Start the development server
npm start


💡 Engineering Excellence: Why Celery + Redis?
Direct API calls to LLMs can take anywhere between 2 to 5 seconds depending on context tokens. If hundreds of users query the application simultaneously without an async queue, the web server threads would bottleneck and crash. By wrapping the pipeline inside Celery + Redis, the application remains highly responsive. The user receives an instant task confirmation, and the heavy calculations run silently in the background.



