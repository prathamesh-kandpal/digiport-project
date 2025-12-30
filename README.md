# DigiPort Admin Portal

DigiPort Admin Portal is a web-based control panel for configuring and managing multi-room 360° telepresence events for the DigiPort / MetaComp platform. 
It provides secure admin login, event creation and configuration, room and stream management, and an integration-ready backend API that other DigiPort clients (mobile, VR, spectator) can consume.

---

## Tech Stack

**Frontend**

- React
- Material-UI (MUI)
- Axios
- JWT-based auth (token stored client-side)

**Backend**

- Node.js
- Express
- MongoDB + Mongoose
- JSON Web Tokens (JWT) for authentication and authorization

---

## Repository Structure

digiport-admin/

backend/

src/

models/ # Mongoose models (User, Event, Room, etc.)

routes/ # Express route handlers (/api/auth, /api/events, /api/rooms, /api/users)

middleware/ # Auth middleware (JWT validation)

services/ # Business logic: Auth, User, Event, Room/Stream services

config/ # DB connection, JWT secret, environment config

server.js # Express app entrypoint

package.json

frontend/

src/

components/ # Reusable UI components

pages/ # Login, Dashboard, EventForm, EventDetails pages

services/ # API service using Axios

context/ # Auth/context providers (if used)

App.js

package.json

README.md # This file


(Exact folders may vary slightly, but this reflects the intended architecture.)

---

## Backend Setup (Node.js / Express)

### 1. Prerequisites

- Node.js (LTS)
- MongoDB instance (local or hosted, e.g., Atlas)

### 2. Environment Variables

Create a `.env` file inside the `backend/` folder:

PORT=5000

MONGO_URI=mongodb://localhost:27017/digiport-admin

JWT_SECRET=your_jwt_secret_here

NODE_ENV=development


Update `MONGO_URI` and `JWT_SECRET` for your environment.

### 3. Install Dependencies

cd backend
npm install


### 4. Run the Backend

npm start # or: node server.js


By default the API will be available at:

- `http://localhost:5000/api/auth`
- `http://localhost:5000/api/events`
- `http://localhost:5000/api/rooms`
- `http://localhost:5000/api/users`

---

## Frontend Setup (React)

### 1. Environment Variables

Inside `frontend/`, create a `.env` file:

REACT_APP_API_BASE_URL=http://localhost:5000/api


This base URL is used by the Axios API service.

### 2. Install Dependencies

cd frontend
npm install


### 3. Run the Frontend

npm start


The React app will start on `http://localhost:3000`.

Make sure the backend is running so that login and API calls succeed.

---

## Core Features

### Authentication

- Admins log in on the **Login Page** with email and password.
- Backend `/api/auth/login` validates credentials and returns a JWT token.
- Frontend stores the token and attaches it to all subsequent API requests in the `Authorization` header.

### Event Management

- Create, read, update, and delete events via the **Dashboard** and **Event Form**.
- Event fields include:
  - Title, description
  - Date, time, duration
  - Capacity and privacy (public / invite-only)
  - Recording flag
  - Associated rooms / streams

### Room & Stream Management

- Configure **rooms** and their 360° camera streams.
- Store room metadata (name, location, camera ID, sector mapping in the 360° panorama) in MongoDB.
- These mappings are designed to drive the 360° merging/streaming services.

### Event Dashboard

- List all events with filtering and quick actions.
- View event details, including configuration and status.
- Designed to integrate with future controls for starting/stopping events and recordings.

---

## API Overview

**Auth**

- `POST /api/auth/login` – Login and retrieve JWT token.
- `POST /api/auth/register` – (Optional) Create new admin user (secured).

**Events**

- `GET /api/events` – List events.
- `GET /api/events/:id` – Get event by ID.
- `POST /api/events` – Create new event.
- `PUT /api/events/:id` – Update event.
- `DELETE /api/events/:id` – Delete event.

**Rooms**

- `GET /api/rooms` – List rooms.
- `POST /api/rooms` – Create room with stream metadata.
- `PUT /api/rooms/:id` – Update room.
- `DELETE /api/rooms/:id` – Delete room.

**Users**

- `GET /api/users` – List admin users (restricted).
- `POST /api/users` – Create admin user (restricted).

All protected routes require a valid JWT token in the `Authorization: Bearer <token>` header.

---

## Integration with 360° Merging / Streaming

The Admin Portal does not directly perform video processing, but its data model and APIs are designed to drive downstream services:

- Event and room configurations in MongoDB define:
  - Which rooms are active in an event.
  - How each room’s 360° stream maps to angular sectors in the composite panorama.
- A future **Merging / Streaming Service** (Python/OpenCV + FFmpeg, Ant Media / cloud streaming) can:
  - Query `/api/events` and `/api/rooms`.
  - Use the stored metadata to start merging streams for a given event.
  - Push a composite 360° stream to DigiPort spectator or VR clients.

---

## Development Notes

- Use `npm run dev` with nodemon (if configured) in the backend for hot reload during development.
- For production, build the frontend (`npm run build`) and deploy backend + frontend behind a reverse proxy or as separate services.
- Error handling is centralized in Express middleware; API responses follow a simple JSON structure: `{ success: boolean, data?: any, message?: string }` (pattern may vary per implementation).

---

## Testing

- Basic manual testing:
  - Start backend and frontend.
  - Register or seed an admin user.
  - Log in through the UI.
  - Create, edit, and delete events.
  - Create and assign rooms to events.
- Automated tests can be added using Jest / Supertest for backend and React Testing Library for frontend (not fully implemented yet).

---

## License

Internal academic project for NYU / MetaComp DigiPort telepresence platform.  
Check with project supervisors before external use or distribution.
