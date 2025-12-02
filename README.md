# Flight Roster System 

This project is a comprehensive backend system built using a microservices architecture to simulate airline operations. The system manages flights, pilots, cabin crew, and passengers as separate services, and aggregates all this data to generate complete flight rosters.

## 📋 Table of Contents
- Project Architecture & Features
- Technology Stack
- Service Details
- Setup & Deployment
- Data Seeding
- API Usage & Endpoints
- Algorithm Logic
- Directory Structure

---

## 🏗 Project Architecture & Features
The system consists of **six main microservices**, each responsible for a specific domain. Services communicate over HTTP.

### **Microservices Overview**
- **Authentication (Auth)**: Secure login and JWT management with access & refresh tokens.
- **Flight Info Service**: Manages flight routes, airports, and aircraft types.
- **Pilot Service**: Handles pilot records including seniority, license restrictions, and range limits.
- **Cabin Service**: Manages cabin crew types (Chief, Chef, Regular).
- **Passenger Service**: Handles passengers, group links (affiliated IDs), and infant passengers.
- **Main System (Orchestrator)**: Gathers data from all services and generates the final flight roster.

### **Key Features**
- **Hybrid Database**: SQL for entities (Pilots, Passengers, etc.) and SQL or MongoDB for Roster output storage.
- **Dockerized Environment**: Start all services with one command using Docker Compose.
- **Automatic Seat Assignment**: Seats families and groups together.
- **Advanced Filtering**: Validates crew compatibility based on certifications, range, aircraft type, etc.

---

## 🛠 Technology Stack
- **Language:** Python 3.11
- **Framework:** FastAPI (high‑performance async web framework)
- **ORM:** SQLAlchemy
- **Databases:**
  - SQLite (default for development)
  - PostgreSQL (production-ready)
  - MongoDB (optional roster storage using PyMongo)
- **Authentication:** OAuth2 (Password Bearer), JWT (Jose), Passlib (Bcrypt)
- **Containerization:** Docker & Docker Compose
- **Data Processing:** Pandas (Excel import)

---

## 📦 Service Details
Each service has its own port and Swagger documentation.

| Service Name       | Port | Description |
|--------------------|------|-------------|
| **Main System**    | 8000 | Orchestrator, roster generator |
| **Pilot Service**  | 8001 | Pilot CRUD and seniority validation |
| **Cabin Service**  | 8002 | Cabin crew CRUD |
| **Passenger Service** | 8003 | Passenger CRUD, infants, group links |
| **Flight Info**    | 8004 | Flights, airports, aircraft types |
| **Auth Service**   | 8005 | Login and token generation |

---

## 🚀 Setup & Deployment
The recommended method is using Docker.

### **Prerequisites**
- Docker & Docker Compose
- Python 3.11+ (only if running scripts locally)

### **Step 1: Start Services with Docker**
Run this in the project root:
```bash
docker-compose up --build
```
This will:
- Build all images
- Create required networks
- Start all services on ports 8000–8005

### **Step 2: Verify Services**
Visit:
- Main System Docs → http://localhost:8000/docs
- Auth System Docs → http://localhost:8005/docs

---

## 💾 Data Seeding
To populate the databases using the provided `veri.xlsx` file:

### **Requirements**
Install dependencies:
```bash
pip install pandas httpx openpyxl
```
Run the script:
```bash
python seed_excel.py
```
The script:
- Retrieves an admin token from Auth Service
- Reads data from `veri.xlsx`
- Sends POST requests to the microservices
- Populates Flights, Pilots, CabinCrew, Passengers

---

## 📡 API Usage & Endpoints
Below is a minimal workflow to operate the full system.

---

### **1. Authentication (Auth Service)**
You must obtain a token before interacting with other services.

**Endpoint:** `POST /auth/token`

**Admin Credentials**:
```json
{
  "username": "admin",
  "password": "adminpass"
}
```
Use the returned `access_token` in headers:
```
Authorization: Bearer <token>
```

---

### **2. Flight Info Service**
Before generating rosters, define the aircraft type and flight.

#### **Create Vehicle Type**
**POST /vehicle-types/**
```json
{
  "name": "A320",
  "max_passengers_default": 150,
  "max_crew_default": 8,
  "seat_map_json": {
    "rows": 25,
    "cols": ["A", "B", "C", "D", "E", "F"]
  }
}
```

#### **Create Flight**
**POST /flights/**
```json
{
  "flight_number": "TK1923",
  "departure": {
    "country": "Turkey",
    "city": "Istanbul",
    "airport_name": "Istanbul Airport",
    "airport_code": "IST"
  },
  "arrival": {
    "country": "Turkey",
    "city": "Ankara",
    "airport_name": "Esenboga Airport",
    "airport_code": "ESB"
  },
  "datetime": "2025-12-01T10:00:00Z",
  "duration_minutes": 60,
  "distance": 350,
  "vehicle_type": "A320",
  "max_passengers": 150,
  "max_crew": 8,
  "menu": ["Chicken", "Pasta"],
  "shared_with": {}
}
```

---

### **3. Pilot Service**
A roster requires at least **1 Senior** and **1 Junior** pilot.

#### Senior Pilot
**POST /pilots/**
```json
{
  "name": "Ahmet Yılmaz",
  "age": 45,
  "gender": "M",
  "nationality": "TR",
  "known_languages": ["Turkish", "English"],
  "vehicle_restriction": "A320",
  "allowed_range": 5000,
  "seniority": "senior"
}
```

#### Junior Pilot
```json
{
  "name": "Elif Demir",
  "age": 29,
  "gender": "F",
  "nationality": "TR",
  "known_languages": ["Turkish", "English"],
  "vehicle_restriction": "A320",
  "allowed_range": 4000,
  "seniority": "junior"
}
```

---

### **4. Cabin Service**
Roster rules require:
- **1 Chief/Senior**
- **4 Regular/Junior** minimum

#### Chief Crew
**POST /attendants/**
```json
{
  "name": "Ayşe Kurt",
  "age": 38,
  "gender": "F",
  "nationality": "TR",
  "attendant_type": "chief",
  "seniority": "senior",
  "vehicle_restriction": ["A320", "B777"],
  "known_languages": ["Turkish", "German"]
}
```

#### Regular Crew (create 3–4 entries)
```json
{
  "name": "Murat Sönmez",
  "age": 25,
  "gender": "M",
  "nationality": "TR",
  "attendant_type": "regular",
  "seniority": "junior",
  "vehicle_restriction": ["A320"],
  "known_languages": ["English"]
}
```

#### Optional Chef
```json
{
  "name": "Hakan Taş",
  "age": 35,
  "attendant_type": "chef",
  "seniority": "senior",
  "chef_recipes": ["Sushi", "Steak"],
  "vehicle_restriction": ["A320"]
}
```

---

### **5. Passenger Service**
**POST /passengers/**
```json
{
  "flight_id": "TK1923",
  "name": "Ali Veli",
  "age": 30,
  "gender": "M",
  "nationality": "TR",
  "seat_type": "economy",
  "affiliated_ids": []
}
```

---

## **6. Main System – Generate a Roster (Most Important)**
Complete example for auto-assignment:

**POST /rosters/generate?store=sql**
```json
{
  "flight_id": "TK1923",
  "flight": {
    "flight_number": "TK1923",
    "distance": 350,
    "vehicle_type": "A320",
    "max_passengers": 150,
    "max_crew": 8
  },
  "candidate_pilots": [
    {
      "id": 1,
      "name": "Ahmet Yılmaz",
      "seniority": "senior",
      "vehicle_restriction": "A320",
      "allowed_range": 5000
    },
    {
      "id": 2,
      "name": "Elif Demir",
      "seniority": "junior",
      "vehicle_restriction": "A320",
      "allowed_range": 4000
    }
  ],
  "candidate_cabin": [
    { "id": 1, "name": "Ayşe Kurt", "attendant_type": "chief", "seniority": "senior", "vehicle_restriction": ["A320"] },
    { "id": 2, "name": "Murat Sönmez", "attendant_type": "regular", "seniority": "junior", "vehicle_restriction": ["A320"] },
    { "id": 3, "name": "Fatma Öztürk", "attendant_type": "regular", "seniority": "junior", "vehicle_restriction": ["A320"] },
    { "id": 4, "name": "Caner Ak", "attendant_type": "regular", "seniority": "junior", "vehicle_restriction": ["A320"] },
    { "id": 5, "name": "Selin Gök", "attendant_type": "regular", "seniority": "junior", "vehicle_restriction": ["A320"] }
  ],
  "passengers": [
    { "id": 101, "name": "Ali Veli", "seat_type": "economy", "affiliated_ids": [102] },
    { "id": 102, "name": "Ayşe Veli", "seat_type": "economy", "affiliated_ids": [101] },
    { "id": 103, "name": "Bebek Veli", "infant": {"age_months": 8, "with_parent_id": 102}, "seat_type": "economy" }
  ],
  "seat_map": ["1A", "1B", "1C", "1D", "2A", "2B", "2C", "2D", "3A", "3B"]
}
```

---

## 🧠 Algorithm Logic
### **Pilot Selection**
- Must match aircraft type
- Must meet flight range
- Crew must contain:
  - At least **1 Senior**
  - At least **1 Junior**
  - Max **2 Trainees**

### **Cabin Crew Selection**
- Certifications must match aircraft type
- Crew composition:
  - 1–4 Chiefs/Seniors
  - 4–16 Regular/Juniors
  - 0–2 Chefs (optional)

### **Passenger Seat Assignment**
- Groups detected via `affiliated_ids`
- Groups seated in consecutive seat blocks
- Infants do not occupy seats

---

## 📂 Directory Structure
```
.
├── docker-compose.yml
├── requirements.txt
├── seed_excel.py
├── veri.xlsx
├── services/
│   ├── auth/
│   ├── cabin_service/
│   ├── flight_info_service/
│   ├── main_system/
│   ├── passenger_service/
│   └── pilot_service/
└── utils/
    ├── roster_utils.py
    └── storage_adapter.py
```

---

