<<<<<<< HEAD
# Path Optimized Nearest Hospital Finder

Emergency response decision-support system that finds the nearest hospital from an accident location using **real road network data** and **Ant Colony Optimization (ACO)**.

**Study area:** Purulia, West Bengal, India  
**Author:** Mitul Roy (Roll No. 35000321072)  
**Institution:** Ramkrishna Mahato Government Engineering College, Purulia

## Features

- OpenStreetMap road network via OSMnx
- Hospital extraction using `amenity=hospital` tags
- Ant Colony Optimization pathfinding with Dijkstra comparison
- Worst-case accident simulation (farthest node from hospitals)
- Interactive React + Leaflet web interface
- Deployable with Docker Compose

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | FastAPI, OSMnx, NetworkX, NumPy, GeoPandas |
| Frontend | React, Vite, Leaflet |
| Deployment | Docker, Docker Compose, Nginx |

## Quick Start (Development)

```bash
# Install dependencies
bash .cursor/install.sh

# Download OSM data (first run, ~5-15 minutes)
cd backend && source ../.venv/bin/activate && PYTHONPATH=. python scripts/prepare_data.py

# Start backend
cd backend && PYTHONPATH=. uvicorn app.main:app --reload --port 8000

# Start frontend (separate terminal)
cd frontend && npm run dev
```

Open http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Service and graph status |
| GET | `/api/hospitals` | List hospitals |
| GET | `/api/route?lat=&lng=&algorithm=aco` | Compute optimized route |
| POST | `/api/simulate` | Simulate worst-case accident |

API docs: http://localhost:8000/docs

## Docker Deployment

```bash
# Build and run
docker compose up --build

# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

On first startup the backend downloads and caches Purulia OSM data in a Docker volume.

## Project Workflow

1. Download drivable road network and hospitals from OpenStreetMap
2. Project graph to UTM for metric distances
3. Map hospital centroids to nearest graph nodes
4. Simulate accident or accept user-selected location
5. Run ACO to find optimized emergency route
6. Visualize route on interactive map with hospital markers

## ACO Parameters

| Parameter | Value |
| --- | --- |
| Ants | 20 |
| Iterations | 100 |
| Alpha (pheromone) | 1 |
| Beta (heuristic) | 2 |
| Evaporation rate | 0.5 |

## License

Academic project for B.Tech CSE final year submission.
=======

>>>>>>> b2efd4c7fb7cfd5de7f9540dd9653ff3a3bf4305
