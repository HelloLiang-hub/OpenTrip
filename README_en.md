<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="frontend/public/art/opentrip-wordmark-light.svg">
    <img src="frontend/public/art/opentrip-wordmark.svg" alt="OpenTrip" width="262" height="64">
  </picture>
</h1>

<p align="center">
  <strong>Self-hosted AI travel planner</strong><br>
  Plan each day, review routes on the map, and share your itinerary as a PNG.
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center">
  <strong><a href="https://120.26.5.224:7861/intro">Try OpenTrip · Friends & Family</a></strong><br>
  For an invitation or other inquiries, contact <a href="mailto:15327550950@163.com">15327550950@163.com</a>
</p>

<p align="center">
  <a href="#features">Features</a> &nbsp;·&nbsp; <a href="#architecture">Architecture</a> &nbsp;·&nbsp; <a href="#roadmap">Roadmap</a> &nbsp;·&nbsp; <a href="#quick-start">Quick start</a> &nbsp;·&nbsp; <a href="#configuration">Configuration</a>
</p>

## Features

### Trip overview

Expand a day to follow the itinerary from your hotel to the last stop. If you plan to visit a museum before heading to the coast, you can compare the suggested visit length with travel time and see whether there is room for lunch.

- **Read by day.** The cover summarizes cities, dates, and stop counts. Transfer days are marked so you can check where you will spend the night.
- **See travel time between stops.** Each stop lists its planned start time, suggested duration, and any reservation reminders. Travel segments show the mode and verified time estimates, with warnings for tight connections.
- **Personalize the itinerary.** Review meal suggestions, hotel recommendations, and indicative prices. Edit individual stop descriptions or save meeting points and booking reminders in shared trip notes.
- **Jump to the map.** Open a specific leg directly from the timeline or view the entire day. Export selected days as a PNG with optional route maps.

### Attraction map

The map and daily stop list stay in sync. Select a stop to highlight the incoming leg, then zoom back out to check the full day for unnecessary backtracking.

| Question | What to do |
| --- | --- |
| How do I get there? | Check distance and estimated time for walking, transit, or driving. Expand transfer steps when available or open directions in Amap. |
| Is this the right location? | Review the matched place and pick a different one if necessary. Retry a missing location or recheck the day's route. |
| What if I change hotels? | Choose a hotel or set separate start and end points. Apply changes to other days in the same city. On transfer days, the new hotel is only the overnight stay. |
| Where can I eat nearby? | Search around a stop for restaurants, parking, or transit. Check distances and select a result on the map. |

Unverified legs are labeled. If the base map fails to load, a route sketch can still show stops with known coordinates.

### More travel tools

- **Travel research.** Use Xiaohongshu or public web results from Tavily to inform planning. See [source selection](docs/TRAVEL-SEARCH.md) (Chinese).
- **Budget and weather.** Expand spending categories for itemized estimates. Check daily temperatures and wind conditions recorded at planning time.
- **Knowledge graph and TT.** Explore how attractions relate to each day or ask TT questions about your trip, such as “Which places on day two require reservations?”

## Architecture

The current `main` branch pairs Vue 3 with FastAPI. Vite builds the frontend during the Docker build. FastAPI serves both the compiled app and the API.

```mermaid
flowchart TD
    UI["Vue 3 · TypeScript"] <-->|HTTP / WebSocket| API["FastAPI · Pydantic"]
    API --> Planner["HelloAgents planner"]
    Planner --> Model["OpenAI-compatible model"]
    Planner --> Search["Travel research · Weather · Hotels"]
    Planner --> Maps["Place matching and route verification"]
    API --> Maps
    API --> Data["Single-user JSON / Multi-user SQLite"]
```

| Module | Responsibilities and source |
| --- | --- |
| Frontend | [Result.vue](frontend/src/views/Result.vue) coordinates dates and views. [TripStory.vue](frontend/src/components/TripStory.vue) renders the timeline and [MapRouteHop.vue](frontend/src/components/MapRouteHop.vue) displays each leg. |
| Tasks and API | [trip.py](backend/app/api/routes/trip.py) accepts planning requests and provides WebSocket updates and status polling. Separate endpoints handle text edits, daily endpoints, and route checks. |
| Agents | [MultiAgentTripPlanner](backend/app/agents/trip_planner_agent.py) coordinates weather, hotel, and planning agents to turn travel research into a daily itinerary. |
| Maps and storage | The [map dispatcher](backend/app/services/map_dispatcher.py) routes provider requests. Single-user deployments save tasks as JSON. The [SQLite store](backend/app/club/store.py) manages accounts and trips in multi-user mode. |

## Roadmap

### OpenTrip 2.0 · In development

**This repository contains the current version of OpenTrip. It does not yet include 2.0.** We are undertaking a full project rewrite and redesigning the agent architecture around **LangChain + LangGraph**. The goal is to let the planner break down travel requests, select tools, and revise the itinerary as new information comes in.

The rewrite focuses on three areas.

- **Hotel selection.** Compare travel times from different neighborhoods against daily routes and intercity transfers.
- **Travel research.** Find destination information relevant to the itinerary, including visit order, reservations, and timing.
- **Dining recommendations.** Match restaurants to meal times and nearby stops to minimize detours.

### Next · In-depth planning with Deep Agents

We plan to use **Deep Agents** to break complex trips into research tasks, compare alternatives, and revisit constraints. For a family trip across several cities, the planner could compare travel times from different hotel districts, then check whether reservations, meals, and intercity transfers fit the daily schedule.

## Quick start

Install Git and Docker with Compose, then clone the repository.

```bash
git clone https://github.com/wangliangjava/OpenTrip.git
cd OpenTrip
cp -n .env.example .env
```

Edit the root `.env` file using the [configuration table](#configuration) below. Then start OpenTrip.

```bash
docker compose up -d --build
```

Open [OpenTrip](http://127.0.0.1:7860), choose a destination and dates, and generate your first itinerary. The [API docs](http://127.0.0.1:7860/docs) are available on the same server.

To troubleshoot startup, run `docker compose logs --tail=100`. To stop the app, run `docker compose down`.

## Configuration

Amap uses separate credentials for server requests and the browser map.

| Feature | Variables | What to provide |
| --- | --- | --- |
| AI planning | `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL_ID` | An OpenAI-compatible endpoint, API key, and model ID |
| Places, weather, and routes | `VITE_AMAP_WEB_KEY` | An Amap Web Service key for the backend |
| Interactive map | `VITE_AMAP_WEB_JS_KEY`, `VITE_AMAP_SECURITY_JS_CODE` | An Amap JS API key and its matching security code |
| Web research (optional) | `TAVILY_API_KEY` | A Tavily key with `XHS_COOKIE` left empty |

You can also configure the model and Amap Web Service under **运行配置** (Runtime settings). After changing browser map credentials, run `docker compose up -d --build` again.

For Xiaohongshu search, configure `XHS_COOKIE` locally. If needed, set `XHS_B1` to the b1 value from local storage. A configured cookie takes precedence over Tavily, even if the search fails. See the [search guide](docs/TRAVEL-SEARCH.md) (Chinese).

## Data and privacy

- The default deployment listens on localhost. Anyone with access shares the same trip history and settings. Keep this instance private. For invitations and separate user accounts, see the [multi-user deployment guide](docs/CLUB-DEPLOY.md) (Chinese).
- Preserve your local `.env` and Docker volume when upgrading. Running `docker compose down -v` removes the volume containing runtime settings.
- Commit only the `.env.example` templates. Browser map credentials are visible in the frontend bundle. Restrict allowed domains and keep backend credentials out of browser code.

## License

OpenTrip is derived from [TripStar](https://github.com/1sdv/TripStar) and distributed under [GPL-2.0](LICENSE). See the [source notice](NOTICE.md) and [photo credits](docs/PHOTO-CREDITS.md).
