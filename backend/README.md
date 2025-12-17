# CMPE331 - Flight Roster System (Backend)

This repository contains the complete Django backend for the CMPE331 Flight Roster System project. The backend provides 4 data-service APIs (Flight, Pilot, Cabin Crew, Passenger), a Main System API (Roster Manager) to orchestrate them, and is secured with JWT authentication.

## Project Structure

The project is built as a single Django monolithic application, with different responsibilities separated into Django "apps":

* `common_api`: Contains shared models like `VehicleType`, `Airport`, etc.
* [cite_start]`flight_api`: Manages flight information [cite: 29-45].
* [cite_start]`crew_api`: Manages the pilot (flight crew) pool [cite: 46-55].
* [cite_start]`cabin_crew_api`: Manages the cabin crew pool [cite: 56-65].
* [cite_start]`passenger_api`: Manages passenger data for flights [cite: 66-76].
* `roster_manager`: Contains the main system logic (Roster creation, crew selection, seat assignment).

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone ...
    ```
2.  **Navigate to the project directory:**
    ```bash
    cd flight-roster-system
    ```
3.  **Create and activate a Python virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
4.  **Install required libraries:**
    ```bash
    pip install -r requirements.txt
    ```
5.  **Create the database tables:**
    (This will create a `db.sqlite3` file locally)
    ```bash
    python manage.py migrate
    ```
6.  **Create a superuser:**
    (This is necessary to log in to the admin panel and the API)
    ```bash
    python manage.py createsuperuser
    ```

## Running the Server

1.  **Start the development server:**
    ```bash
    python manage.py runserver
    ```
2.  **Access the Admin Panel:**
    You can log in at `http://127.0.0.1:8000/admin/` using the superuser credentials you just created.

    **Note:** To test the system, you must use the Admin panel to create test data (e.g., `VehicleTypes`, `Airports`, `Flights`, `Pilots`, `CabinAttendants`, and `Passengers`).

## API Usage Guide

All API endpoints are prefixed with `/api/v1/` and require JWT Authentication.

### Step 1: Get Authentication Token

First, you must send a `POST` request to the token endpoint to get an `access` token.

* **Endpoint:** `POST /api/token/`
* **Request Body:**
    ```json
    {
        "username": "YOUR_SUPERUSER_USERNAME",
        "password": "YOUR_SUPERUSER_PASSWORD"
    }
    ```
* **Response:**
    ```json
    {
        "refresh": "...",
        "access": "YOUR_ACCESS_TOKEN"
    }
    ```
Use this `access` token in the header for all subsequent requests: `Authorization: Bearer <YOUR_ACCESS_TOKEN>`

### Step 2: Main System API (Roster Manager)

This is the primary API for interacting with the system's logic.

* **`POST /api/v1/rosters/`**
    * **Description:** The main Roster Generation method. This is the "brain" of the project.
    * **Request Body:**
        ```json
        {
            "flight_number": "TK1923"
        }
        ```
    * **Business Logic:**
        1.  Finds the flight specified by `flight_number`.
        2.  **Pilot Selection:** Selects pilots based on constraints (1 Senior, 1 Junior, 0-2 Trainees).
        3.  **Cabin Crew Selection:** Selects cabin crew based on constraints (1-4 Chiefs, 4-16 Regulars, 0-2 Chefs).
        4.  **Menu Logic:** If a Chef is selected, a random recipe is associated with the roster.
        5.  Saves the complete assignment to the database.

* **`GET /api/v1/rosters/{flight_number}/`**
    * **Description:** Retrieves the details of a previously generated Roster, including the assigned pilots and cabin crew.

### Step 3: Roster Display APIs (Views)

[cite_start]These endpoints provide the generated roster data in the 3 specific formats required by the project specifications [cite: 19-22].

* **`GET /api/v1/rosters/{flight_number}/tabular-view/`**
    * **Description:** Returns a single, flat list of all personnel (Flight Crew, Cabin Crew, Passengers) with their Type, ID, and Name, as required for the "Tabular View".

* **`GET /api/v1/rosters/{flight_number}/extended-view/`**
    * **Description:** Returns data formatted for the "Extended View," with three separate lists for `flight_crew`, `cabin_crew`, and `passengers`.

* **`GET /api/v1/rosters/{flight_number}/plane-view/`**
    * [cite_start]**Description:** Returns data for the "Plane View," [cite: 20-21] including the `seat_plan_json` and a `seat_map`.
    * **Business Logic:** This endpoint runs the `assign_seats` service, which:
        1.  Filters out infant passengers (age 0-2).
        2.  [cite_start]Attempts to seat "affiliated passengers" [cite: 73-74] next to each other.
        3.  Assigns remaining passengers to `business` or `economy` seats based on the `seat_plan_json`.

### Step 4: Data Service APIs (CRUD & Filtering)

These APIs are used to manage the raw data. They all support `GET` (List), `POST` (Create), `GET /id/` (Retrieve), `PUT /id/` (Update), and `DELETE /id/` (Delete).

* **`GET /api/v1/flights/`**
    * **Filters:** `?source_airport_id=`, `?destination_airport_id=`, `?departure_time__date=`, `?vehicle_type_id=`
* **`GET /api/v1/pilots/`**
    * **Filters:** `?seniority_level=`, `?vehicle_restriction_id=`, `?allowed_range_km__gte=`, `?languages=`
* **`GET /api/v1/cabin-crew/`**
    * **Filters:** `?attendant_type=`, `?vehicle_restrictions=`
* **`GET /api/v1/passengers/`**
    * **Filters:** `?flight=`, `?seat_type=`
* **`GET /api/v1/vehicle-types/`** (Read-Only)
* **`GET /api/v1/airports/`** (Read-Only)
* **`GET /api/v1/languages/`** (Read-Only)
* **`GET /api/v1/airlines/`** (Read-Only)