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
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp; <a href="#configuration">Configuration</a> &nbsp;·&nbsp; <a href="#data-and-privacy">Data and privacy</a> &nbsp;·&nbsp; <a href="#license">License</a>
</p>

## Plan, review, and share

| Task | What you can do |
| --- | --- |
| Plan each day | Review places, transport, and weather. Edit travel notes and descriptions along the way. |
| Check the route | Inspect individual legs on the map and choose where each day starts and ends. |
| Explore the details | Check the budget breakdown (beta), browse the knowledge graph, or ask TT about your itinerary. |
| Share your trip | Export one or more days as a PNG with optional route maps. Configure a public homepage to include a QR code. |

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
