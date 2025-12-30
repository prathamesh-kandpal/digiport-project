# digiport-project

This repository contains the code for the NYU Courant CSCI-GA 3812 Fall 2025 MetaComp DigiPort project.

Ultimately we aim to create low-cost telepresence events. Specifically this semester we focused on setting up initial infrastructure that can be built upon in future semesters.

This project can be broken down into 3 components:

1) The Admin Portal  
2) The Video Merging  
3) The Streaming Infrastructure  

The breakdown of project responsibilities is as follows:
- Prathamesh Kandpal (plk7197@nyu.edu)
  - The Admin Portal
- Ruslan Manoharan (rm7183@nyu.edu)
  - The Video Merging and Streaming Infrastructure
- Yiwei Zhou (yz10613@nyu.edu)
  - Project Report    

Below you will find detailed explanations of the available artifacts and how to set them up so further work can be done.

---

## 1) The Admin Portal

DigiPort Admin Portal is a web-based control panel for configuring and managing multi-room 360° telepresence events for the DigiPort / MetaComp platform. 
It provides secure admin login, event creation and configuration, room and stream management, and an integration-ready backend API that other DigiPort clients (mobile, VR, spectator) can consume.

---

### Tech Stack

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

### Repository Structure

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

### Backend Setup (Node.js / Express)

#### 1. Prerequisites

- Node.js (LTS)
- MongoDB instance (local or hosted, e.g., Atlas)

#### 2. Environment Variables

Create a `.env` file inside the `backend/` folder:

PORT=5000

MONGO_URI=mongodb://localhost:27017/digiport-admin

JWT_SECRET=your_jwt_secret_here

NODE_ENV=development


Update `MONGO_URI` and `JWT_SECRET` for your environment.

#### 3. Install Dependencies

cd backend
npm install


#### 4. Run the Backend

npm start # or: node server.js


By default the API will be available at:

- `http://localhost:5000/api/auth`
- `http://localhost:5000/api/events`
- `http://localhost:5000/api/rooms`
- `http://localhost:5000/api/users`

---

### Frontend Setup (React)

#### 1. Environment Variables

Inside `frontend/`, create a `.env` file:

REACT_APP_API_BASE_URL=http://localhost:5000/api


This base URL is used by the Axios API service.

#### 2. Install Dependencies

cd frontend
npm install


#### 3. Run the Frontend

npm start


The React app will start on `http://localhost:3000`.

Make sure the backend is running so that login and API calls succeed.

---

### Core Features

#### Authentication

- Admins log in on the **Login Page** with email and password.
- Backend `/api/auth/login` validates credentials and returns a JWT token.
- Frontend stores the token and attaches it to all subsequent API requests in the `Authorization` header.

#### Event Management

- Create, read, update, and delete events via the **Dashboard** and **Event Form**.
- Event fields include:
  - Title, description
  - Date, time, duration
  - Capacity and privacy (public / invite-only)
  - Recording flag
  - Associated rooms / streams

#### Room & Stream Management

- Configure **rooms** and their 360° camera streams.
- Store room metadata (name, location, camera ID, sector mapping in the 360° panorama) in MongoDB.
- These mappings are designed to drive the 360° merging/streaming services.

#### Event Dashboard

- List all events with filtering and quick actions.
- View event details, including configuration and status.
- Designed to integrate with future controls for starting/stopping events and recordings.

---

### API Overview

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

### Integration with 360° Merging / Streaming

The Admin Portal does not directly perform video processing, but its data model and APIs are designed to drive downstream services:

- Event and room configurations in MongoDB define:
  - Which rooms are active in an event.
  - How each room’s 360° stream maps to angular sectors in the composite panorama.
- A future **Merging / Streaming Service** (Python/OpenCV + FFmpeg, Ant Media / cloud streaming) can:
  - Query `/api/events` and `/api/rooms`.
  - Use the stored metadata to start merging streams for a given event.
  - Push a composite 360° stream to DigiPort spectator or VR clients.

---

### Development Notes

- Use `npm run dev` with nodemon (if configured) in the backend for hot reload during development.
- For production, build the frontend (`npm run build`) and deploy backend + frontend behind a reverse proxy or as separate services.
- Error handling is centralized in Express middleware; API responses follow a simple JSON structure: `{ success: boolean, data?: any, message?: string }` (pattern may vary per implementation).

---

### Testing

- Basic manual testing:
  - Start backend and frontend.
  - Register or seed an admin user.
  - Log in through the UI.
  - Create, edit, and delete events.
  - Create and assign rooms to events.
- Automated tests can be added using Jest / Supertest for backend and React Testing Library for frontend (not fully implemented yet).

---

## 2) The Video Merging

The goal of the video merging component is to take **N different 360-degree room video streams** and merge them into **a single composite 360 stream**.

To make this tractable for an initial prototype, we make the following simplifying assumptions:

- All room streams share the **same static background**
- Objects or people in different room streams **do not overlap spatially**
- All room streams use the **same camera position, resolution, and projection**
- Streams are time-synchronized (or close enough for demo purposes)

### Merging Strategy

Rather than performing full semantic segmentation or depth reasoning, we use a **background-difference–based compositing approach**:

1. A single background frame is captured from an empty room
2. Each room stream is compared against this background
3. Pixels that differ significantly from the background are treated as foreground
4. Foreground pixels from each room are overlaid onto a shared output frame

This approach is:
- Computationally lightweight
- Easy to reason about
- Well-suited for controlled environments and demos

---

### Merging Code Overview

There are two merging-related scripts in this repository:

- `merge_bg_live.py`  
  - Early prototype that used a live background stream  
  - Not used in the final demo  

- `merge_bg_static.py`  
  - Final version used in the demo  
  - Uses a **single static background image**
  - This is the recommended entry point

#### How `merge_bg_static.py` Works

1. **Load background**
   - Loads `bg_frame_small.png`
   - Resizes it to the target output resolution
   - Converts it to grayscale for faster comparisons

2. **Open room streams**
   - Uses OpenCV (`cv2.VideoCapture`) to open each HLS room stream
   - Streams are defined in the `ROOM_STREAMS` list

3. **Per-frame merging loop**
   - For every iteration:
     - Read one frame from each room stream
     - Resize frames to match output resolution
     - Convert frames to grayscale
     - Compute absolute difference from the background
     - Threshold the difference to generate a binary foreground mask
     - Clean the mask using morphological operations
     - Overlay detected foreground pixels onto the output frame

4. **Publish merged output**
   - The merged frame is sent as raw video into FFmpeg
   - FFmpeg encodes it as H.264
   - The encoded video is published to an RTMP endpoint
   - Ant Media Server then makes this stream available to viewers

This loop runs continuously, producing a **live merged stream**.

---

## 3) The Streaming Infrastructure

To demonstrate the merging logic in a realistic way, we set up a full end-to-end streaming pipeline. This pipeline ingests multiple video streams, processes them, and outputs a new live stream.

The streaming system consists of three main components:

1) Simulated 360-degree videos  
2) A cloud virtual machine (VM)  
3) Ant Media Server (AMS)  

---

### The Simulated Videos

We did not have access to physical 360 cameras for this project. Instead, we created **simulated 360-degree videos** using [Blender](https://www.blender.org/download/).

- The Blender project file is `Simulation.blend`
- Each video represents the same room with a different object present
- Videos were rendered as equirectangular (2:1) frames
- Metadata was injected using [Google’s Spatial Media](https://github.com/google/spatial-media/releases) tool so players recognize them as 360 videos

For the streaming demo, we use three lightweight, 1-second loopable videos:

- `room1_small.mp4`
- `room2_small.mp4`
- `room3_small.mp4`

These videos are streamed on loop and act as our simulated “room cameras.”

---

### The Cloud VM

All streaming and merging runs on a **Google Cloud Platform (GCP) virtual machine**.

We chose a cloud VM because:

- Local compute resources were insufficient for stable streaming + merging
- GCP provided free student credits
- A VM provides a **public IP address**, simplifying live streaming access
- This setup more closely resembles real-world deployment scenarios

The VM acts as:
- A streaming hub
- A processing node
- A single point of access for viewers

---

### The Ant Media Server (AMS)

Ant Media Server is a real-time media server that supports:

- RTMP ingest
- HLS playback
- WebRTC (not used in this project)

In this project, AMS is used as the **streaming backbone**, not as a video processor.

Specifically, AMS is responsible for:

- Receiving RTMP streams from FFmpeg
- Assigning each stream a unique stream ID
- Converting RTMP streams into HLS (`.m3u8`) playlists
- Making streams accessible via HTTP
- Hosting the final merged output stream

AMS does **not** perform merging, filtering, or vision logic. All video processing happens in Python via OpenCV.

---

## Merging + Streaming Setup Guide

Follow the steps below to reproduce the streaming demo.

### 1) Create a GCP VM

Create a Linux VM with roughly the following specs:

- OS: Ubuntu 22.04 LTS
- CPU: 2 vCPUs
- Memory: 4–8 GB RAM
- Disk: 30+ GB
- Networking:
  - Allow HTTP (port 80)
  - Allow HTTPS (port 443)
  - Allow custom ports:
    - 5080 (AMS web & HLS)
    - 1935 (RTMP)

---

### 2) Clone the Repository on the VM


- ```git clone https://github.com/prathamesh-kandpal/digiport-project.git```
- ```cd digiport-merging-streaming```

### 3) Install Python Dependencies

Make sure Python 3 is installed on the VM, then install these required packages:

- ```sudo apt update```
- ```sudo apt install -y openjdk-11-jre-headless ffmpeg python3 python3-pip unzip```
- ```pip3 install numpy opencv-python-headless```

### 4) Install Ant Media Server (AMS)

Download and extract Ant Media Server (Community Edition):

- ```wget https://github.com/ant-media/Ant-Media-Server/releases/download/ams-v2.6.3/ant-media-server-community-2.6.3.zip```
- ```unzip ant-media-server-community-2.6.3.zip -d antmedia```
- ```cd antmedia```

### 5) Start AMS

- ```cd ant-media-server```
- ```./start.sh```

The AMS web interface should now be accessible at: ```http://<VM_PUBLIC_IP>:5080```

Set up a new account with an email address and password of your choice. 

### 6) Create Example Room Streams

Since we don't have actual video streams from 360 cameras, we will simulate them using the videos in the repo. Open **three seperate terminal windows** on the VM. In each terminal, navigate to the repo directory and run one of these commands:

- ```ffmpeg -re -stream_loop -1 -i room1_small.mp4 -c copy -f flv rtmp://localhost/LiveApp/room1```
- ```ffmpeg -re -stream_loop -1 -i room2_small.mp4 -c copy -f flv rtmp://localhost/LiveApp/room2```
- ```ffmpeg -re -stream_loop -1 -i room3_small.mp4 -c copy -f flv rtmp://localhost/LiveApp/room3```

You should now see all three streams listed in the AMS live streams dashboard.

### 7) Start the Merging Service

In a new Terminal Window:

- ```cd merging```
- ```python3 merge_bg_static.py```

This will
- Pull the three room streams from AMS
- Apply the background-based merging logic
- Publish a new merged stream back to AMS

The merged stream will appear in the AMS dashboard and can be viewed as HLS.

## Notes for Future Work

### Videos with Motion
We attempted to create videos with moving objects to test if the merging code could capture the motion properly. We ran into an issue where the quality of the video was too low and caused the background to be randomly grainly. Since our merging depends on a static background, this random graininess impacted the merging. I would suggest either 1) Creating test videos with a 360 camera if available (this is ideal), or 2) creating higher quality 360 test videos.

### Streaming Infrastructure
We had one single VM handle both the simulated video streaming AND the merging streaming. Because of this level of strain on a small VM I would suggets experimenting with using 2 VMs, one for simulating video streams and one for handling the merging and streaming the merged video.

### Merging Logic
The merging logic used relied on a basic difference in pixel intensity calculation. This was done just to get a basic understanding on merging videos and also to have a more lightweight service running on the VM. If possible, it would be better to explore other merging methods such as training a light model to handle the merging. Decide on a balance between accurate merging handling and streaming latency.

### Identifying what an "Event" is and Connecting the Portal to the Streams
DigiPort aims to create telepresence events. We know these events will require merging loging, streaming logic, and an interface for managing the events. However these are just the starting blocks, and more work needs to be done on figuring out what needs to be put together to create some sort of "Event." We personally imagine an event being like a scheduled Zoom meeting that users can join into. One possible avenue for further work could be setting up  script in the merging code which updates a database with the link to a merged video stream, which can then be accessed by the admin portal code so that a newly created event is linked to a video stream. Take time to identify what other components are needed and work from there.












