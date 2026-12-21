# Frontend Developer Integration Guide - `every.go` API

Welcome to the **every.go** backend API integration guide. This document provides all the endpoints, request/response formats, authentication guidelines, and payloads needed for frontend developers.

---

## 1. Base URL & Setup
- **Base URL**: `http://localhost:9400`
- **Interactive Swagger Docs**: `http://localhost:9400/api-docs` (Available when the backend is running)
- **CORS**: Fully enabled for all origins (`*`).

---

## 2. Standardized Response Format

### Success Response
All successful API responses are wrapped in a standard structure:
```json
{
  "success": true,
  "data": { ... },
  "timestamp": "2026-12-21T17:40:00.000Z"
}
```

### Error Response
```json
{
  "success": false,
  "statusCode": 400,
  "message": "Validation error message or description",
  "path": "/api/endpoint",
  "timestamp": "2026-12-21T17:40:00.000Z"
}
```

---

## 3. Authentication & Headers

- **Token Type**: JWT (JSON Web Token)
- **Header format**:
  ```http
  Authorization: Bearer <your_access_token>
  ```

---

## 4. API Endpoints Reference

### A. Authentication (`/auth`)

#### 1. Login
- **URL**: `POST /auth/login`
- **Request Body**:
  ```json
  {
    "email": "passenger@every.go",
    "password": "password123"
  }
  ```
- **Response Data**:
  ```json
  {
    "accessToken": "eyJhbGciOi...",
    "user": {
      "id": "3",
      "email": "passenger@every.go",
      "name": "John Doe",
      "role": "passenger"
    }
  }
  ```

---

### B. Users (`/users`)

#### 1. Get All Users
- **URL**: `GET /users`
- **Auth**: Required (Bearer Token)

#### 2. Get User By ID
- **URL**: `GET /users/:id`

#### 3. Register User
- **URL**: `POST /users`
- **Request Body**:
  ```json
  {
    "email": "newuser@every.go",
    "name": "Jane Doe",
    "password": "securepassword",
    "role": "passenger"
  }
  ```

#### 4. Update User
- **URL**: `PATCH /users/:id`

#### 5. Delete User
- **URL**: `DELETE /users/:id`

---

### C. Routes & Schedules (`/routes`)

#### 1. Get All Routes
- **URL**: `GET /routes`

#### 2. Get Route By ID
- **URL**: `GET /routes/:id`

#### 3. Create Route (Admin)
- **URL**: `POST /routes`
- **Request Body**:
  ```json
  {
    "origin": "Kigali",
    "destination": "Musanze",
    "distanceKm": 95,
    "estimatedMinutes": 100,
    "fareAmount": 2000
  }
  ```

#### 4. Get All Schedules
- **URL**: `GET /routes/schedules/all?routeId=r1`

#### 5. Create Schedule (Admin)
- **URL**: `POST /routes/schedules`
- **Request Body**:
  ```json
  {
    "routeId": "r1",
    "busNumber": "RAD 105 E",
    "departureTime": "02:00 PM",
    "totalSeats": 30
  }
  ```

---

### D. Buses / Fleet (`/buses`)

#### 1. Get All Buses
- **URL**: `GET /buses`

#### 2. Register Bus (Admin)
- **URL**: `POST /buses`
- **Request Body**:
  ```json
  {
    "plateNumber": "RAD 505 F",
    "model": "BYD Electric Bus",
    "capacity": 30,
    "status": "active",
    "batteryLevel": 95
  }
  ```

#### 3. Update Bus
- **URL**: `PATCH /buses/:id`

#### 4. Delete Bus
- **URL**: `DELETE /buses/:id`

---

### E. Bookings (`/bookings`)

#### 1. Get All Bookings
- **URL**: `GET /bookings?userId=3`

#### 2. Create Booking
- **URL**: `POST /bookings`
- **Request Body**:
  ```json
  {
    "userId": "3",
    "scheduleId": "s1",
    "seatNumber": 14,
    "amountPaid": 2500,
    "paymentMethod": "momo"
  }
  ```

#### 3. Cancel Booking
- **URL**: `PATCH /bookings/:id/cancel`

#### 4. Delete Booking
- **URL**: `DELETE /bookings/:id`

---

### F. Reports & Analytics (`/reports`)

#### 1. Get All Reports
- **URL**: `GET /reports`

#### 2. Get Report By ID
- **URL**: `GET /reports/:id`

#### 3. Create Custom Report
- **URL**: `POST /reports`
- **Request Body**:
  ```json
  {
    "title": "Monthly Financial Report",
    "type": "financial",
    "generatedBy": "admin",
    "summary": "Total monthly revenue: 1,500,000 RWF"
  }
  ```
  *(Supported types: `financial`, `operational`, `fleet`, `system`)*

#### 4. Generate Automated System Analytics
- **URL**: `POST /reports/generate-analytics`
- **Description**: Triggers automated system data aggregation and saves an analytical report.

#### 5. Delete Report
- **URL**: `DELETE /reports/:id`
