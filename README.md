# Hotel Booking System - GraphQL API

## Project Overview
This project is a fully functional GraphQL API for a Hotel Booking System. It allows clients to manage hotels, rooms, guests, and the complete lifecycle of a reservation. The backend is built using Python, Flask, Graphene (for GraphQL), and SQLAlchemy (for SQLite database management).

### Key Features
*   **Search Availability:** Check for available rooms given specific check-in and check-out dates, automatically filtering out overlapping existing reservations.
*   **Create Reservations:** Securely book a room for a guest. The system calculates the total price dynamically and prevents double-booking of occupied rooms.
*   **Guest Management:** Track guest details and view comprehensive booking histories.
*   **Hotel Details:** View rich data about hotels, including their aggregated amenities and all associated rooms.
*   **Status Updates:** Transition reservations from `CONFIRMED` to `CHECKED_IN` or other statuses.

---

## Technology Stack
*   **Language:** Python 3
*   **Web Framework:** Flask
*   **GraphQL Library:** Graphene & Flask-GraphQL
*   **ORM (Database):** SQLAlchemy
*   **Database:** SQLite (Local file-based)

---

## Project Structure
```text
GraphQL_MiniProject/
|
|-- app.py                     # Main application entry point & web server configuration
|-- db.py                      # Database connection and initialization setup
|-- models.py                  # SQLAlchemy physical database schemas (Tables & Relationships)
|-- schema.py                  # GraphQL type definitions, Queries, and Mutations logic
|-- seed.py                    # Utility script to insert initial test data (Hotels, Rooms, etc.)
|-- hotel_booking.sqlite       # The live SQLite database file (auto-generated)
|-- venv/                      # Python virtual environment containing dependencies
\-- README.md                  # This documentation file
```

### File Breakdown
*   **`models.py`**: Defines the physical SQL tables (`Hotel`, `Room`, `Guest`, `Reservation`, `Amenity`) and their parent/child relationships.
*   **`schema.py`**: The core GraphQL logic. It translates models to GraphQL types and contains the intricate logic for mutations (like booking dates validation) and queries (like checking overlapping dates for availability).
*   **`db.py`**: Connects the code to the `hotel_booking.sqlite` file via an SQLAlchemy engine.
*   **`seed.py`**: Wipes the DB and inserts dummy data ("Grand Azure Hotel", rooms, amenities, "John Doe") so the system can be tested immediately.
*   **`app.py`**: The Flask server that listens on port `5000` and exposes the `/graphql` route to the world.

---

## Setup & Execution Instructions

### 1. Activating the Environment
Ensure your Python virtual environment is activated before running the project. Open your terminal in the project directory and run:
```bash
source venv/bin/activate
```
*(You should see `(venv)` prepended to your bash prompt)*

### 2. Seeding the Database (Optional but Recommended)
If you want to start fresh or reload the initial test data:
```bash
python seed.py
```
*Note: This will recreate the `hotel_booking.sqlite` file and insert test data.*

### 3. Running the Server
Start the Flask web server by running:
```bash
python app.py
```
If successful, your terminal will print: `* Running on http://127.0.0.1:5000`

---

## How to Test the API

With the server running (`python app.py`), you can test the endpoints.

### Method A: Using GraphiQL (Browser UI)
1. Open your web browser and navigate to: `http://127.0.0.1:5000/graphql`
2. You will be greeted by the GraphiQL interactive playground.
3. Paste any Query or Mutation in the left panel and click the **Run (Play button)** at the top.

### Method B: Using Postman / Curl
You can send HTTP POST requests directly to `http://127.0.0.1:5000/graphql` containing a JSON body with your query. Make sure to set the `Content-Type` header to `application/json`.

---

## GraphQL Examples

Here are the sample queries and mutations you can copy/paste directly into GraphiQL to test the system endpoints.

### 1. Find Available Rooms (Query)
*Checks availability against existing reservation dates.*
```graphql
query {
  availableRooms(checkIn: "2024-02-01", checkOut: "2024-02-05") {
    hotel { name }
    roomNumber
    roomType
    pricePerNight
  }
}
```

### 2. View Hotel Details (Query)
*Fetches a hotel, passing down all amenities and respective rooms in a single request.*
```graphql
query {
  hotel(id: 1) {
    name
    starRating
    amenities { name }
    rooms {
      roomNumber
      roomType
      pricePerNight
    }
  }
}
```

### 3. Get Guest Booking History (Query)
*Fetches the guest details and resolves the nested hotel and room data for their past reservations.*
```graphql
query {
  guest(id: 1) {
    firstName
    lastName
    reservations {
      hotel { name }
      room { roomNumber }
      checkInDate
      checkOutDate
      status
    }
  }
}
```

### 4. Create a Reservation (Mutation)
*Calculates price, verifies no double-booking for those dates, and secures the room.*
```graphql
mutation {
  createReservation(input: {
    roomId: 1
    guestId: 1
    checkInDate: "2024-03-01"
    checkOutDate: "2024-03-05"
  }) {
    reservation {
      id
      totalPrice
      status
    }
  }
}
```

### 5. Check-In a Guest (Mutation)
*Updates a reservation's state.*
```graphql
mutation {
  checkIn(input: {
    reservationId: 1
  }) {
    reservation {
      id
      status
    }
  }
}
```

---

## Accessing the Database Directly
If you want to view the raw data directly from the SQLite database file (`hotel_booking.sqlite`):
1. Install an extension like "SQLite Viewer" in VS Code.
2. Click on the `.sqlite` file in the sidebar to view the structured row data.
3. *Alternatively*, in your terminal run: `sqlite3 hotel_booking.sqlite`. Then use commands like `.tables` to view tables, or standard SQL like `SELECT * FROM hotel;` (ensure you type `.quit` to exit).
