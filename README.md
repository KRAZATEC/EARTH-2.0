<a href="#explore-the-map"><img src="docs/media/earth.svg" width="100%" alt="EARTH 2.0 · Planetary Explorer. Open the interactive earthquake map."></a>

<p align="center">
  <a href="#explore-the-map"><strong>Explore the map</strong></a> &nbsp;·&nbsp;
  <a href="#launch-the-globe"><strong>Launch the globe</strong></a> &nbsp;·&nbsp;
  <a href="#saved-views"><strong>Saved views</strong></a> &nbsp;·&nbsp;
  <a href="#query-the-data"><strong>Try the API</strong></a> &nbsp;·&nbsp;
  <a href="docs/sources.md"><strong>Data sources</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/KRAZATEC/EARTH-2.0/actions/workflows/ci.yml"><strong>Build checks</strong></a>
</p>

**Where did earthquakes strike near Indonesia, and how close were they to densely populated areas?** Pick an epicentre, compare it with a dated population grid, then share the exact camera angle and time window. EARTH 2.0 puts seven themes on a single 3D globe.

[![Desktop globe centred on Indonesia with country indicators, earthquake markers and a playback timeline](docs/media/desktop.png)](#launch-the-globe)

<details>
<summary><b>Compare the same region with 2020 population density</b></summary>

[![WorldPop density in Indonesia and an offshore event with time, depth and review status](docs/media/density.png)](#saved-views)

Purple to yellow shows increasing density in people per km². Grey means zero. Transparent cells have no data. An epicentre marks a location. Estimating people affected would also require a shaking footprint, an exposure model and uncertainty estimates.

</details>

<details>
<summary><b>See the phone layout and touch controls</b></summary>

<p align="center"><img src="docs/media/mobile.png" width="310" alt="Mobile globe with Layers and country controls above the map"></p>

Drag to rotate and pinch to zoom. Tap **Layers** to change the map, or tap the country name to open its profile and event list.

</details>

## Explore the map

**Try it here on GitHub.** Zoom into the islands, then select a marker to inspect its magnitude, depth and UTC time. Orange marks M5.0 and above. Teal marks M4.5–4.9.

```geojson
{"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"Point","coordinates":[128.169,-6.5506]},"properties":{"Place":"253 km NNE of Lospalos, Timor Leste","Magnitude":4.5,"Depth (km)":304.53,"UTC":"2026-12-13 13:06","USGS":"us7000u60h","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[129.1467,-4.0636]},"properties":{"Place":"83 km SSE of Amahai, Indonesia","Magnitude":4.5,"Depth (km)":115.3,"UTC":"2026-12-13 06:06","USGS":"us7000u5yi","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[138.6842,-1.1657]},"properties":{"Place":"268 km NW of Abepura, Indonesia","Magnitude":4.5,"Depth (km)":10,"UTC":"2026-12-12 19:38","USGS":"us7000u5wd","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[126.96,-6.9536]},"properties":{"Place":"173 km N of Lospalos, Timor Leste","Magnitude":4.5,"Depth (km)":388.99,"UTC":"2026-12-12 16:16","USGS":"us7000u5vq","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[126.5693,2.803]},"properties":{"Place":"199 km NW of Tobelo, Indonesia","Magnitude":5.4,"Depth (km)":51.34,"UTC":"2026-12-12 11:20","USGS":"us7000u5ua","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[125.4989,5.5154]},"properties":{"Place":"12 km ESE of Bukid, Philippines","Magnitude":4.9,"Depth (km)":207.32,"UTC":"2026-12-12 09:27","USGS":"us7000u5u2","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[126.7187,2.7082]},"properties":{"Place":"179 km NW of Tobelo, Indonesia","Magnitude":4.6,"Depth (km)":46.58,"UTC":"2026-12-12 08:17","USGS":"us7000u5tm","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[107.9608,-9.706]},"properties":{"Place":"247 km SSW of Cilacap, Indonesia","Magnitude":4.6,"Depth (km)":10,"UTC":"2026-12-12 03:25","USGS":"us7000u5sj","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[126.7571,2.7403]},"properties":{"Place":"178 km NW of Tobelo, Indonesia","Magnitude":5,"Depth (km)":35,"UTC":"2026-12-12 01:20","USGS":"us7000u5s0","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[125.8271,4.3731]},"properties":{"Place":"120 km SSE of Sarangani, Philippines","Magnitude":4.9,"Depth (km)":88.83,"UTC":"2026-12-11 16:24","USGS":"us7000u5m4","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[130.2902,-7.9559]},"properties":{"Place":"Pulau Pulau Tanimbar, Indonesia","Magnitude":5.1,"Depth (km)":10,"UTC":"2026-12-10 16:22","USGS":"us6000uhhj","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[111.4983,-8.5909]},"properties":{"Place":"61 km SSW of Trenggalek, Indonesia","Magnitude":5,"Depth (km)":64.45,"UTC":"2026-12-09 18:01","USGS":"us6000uhb3","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[104.5226,-6.3793]},"properties":{"Place":"133 km SW of Bandar Lampung, Indonesia","Magnitude":4.5,"Depth (km)":38.14,"UTC":"2026-12-09 12:03","USGS":"us6000uh7f","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[122.9091,3.8238]},"properties":{"Place":"268 km SSE of Tabiauan, Philippines","Magnitude":5.3,"Depth (km)":544.1,"UTC":"2026-12-09 11:07","USGS":"us6000uh77","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[131.4254,-6.0713]},"properties":{"Place":"154 km WSW of Tual, Indonesia","Magnitude":4.6,"Depth (km)":35,"UTC":"2026-12-09 09:54","USGS":"us6000uh70","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[123.6372,0.0628]},"properties":{"Place":"82 km SE of Gorontalo, Indonesia","Magnitude":4.6,"Depth (km)":159.5,"UTC":"2026-12-08 20:10","USGS":"us6000uh1e","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[128.1716,-7.4437]},"properties":{"Place":"175 km NE of Lospalos, Timor Leste","Magnitude":4.9,"Depth (km)":138.3,"UTC":"2026-12-08 05:55","USGS":"us6000ugxw","marker-color":"#218c86","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[116.7154,-8.3377]},"properties":{"Place":"18 km NNE of Labuan Lombok, Indonesia","Magnitude":5,"Depth (km)":10,"UTC":"2026-12-08 01:03","USGS":"us6000ugww","marker-color":"#e66a29","marker-size":"small"}},
{"type":"Feature","geometry":{"type":"Point","coordinates":[126.4695,7.0431]},"properties":{"Place":"2 km ESE of Tarragona, Philippines","Magnitude":4.6,"Depth (km)":146.96,"UTC":"2026-12-07 12:22","USGS":"us6000ug9i","marker-color":"#218c86","marker-size":"small"}}]}
```

[Open all 105 epicentres](docs/maps/earthquakes.geojson) · [Explore three modelled shipping routes](docs/maps/routes.geojson) · [Inspect the source records](catalog/usgs.json)

This map shows **19 earthquakes** in the box 95°–141° E, 12° S–8° N over the seven days ending 14 December 2026 at 09:14 UTC. The box includes offshore events and neighbouring countries. The app can show more events as you zoom out.

### Can you find the largest and deepest earthquakes?

<details>
<summary>Hint · Look around Tobelo and the Sulu Sea</summary>

Six events reached M5.0. Zoom in northwest of Tobelo to separate the nearby markers. Compare those depths with the orange point south-southeast of Tabiauan.

</details>

<details>
<summary>Reveal both records and check the numbers</summary>

| Record | Location | Magnitude | Depth | UTC |
| --- | --- | ---: | ---: | --- |
| [Largest magnitude](https://earthquake.usgs.gov/earthquakes/eventpage/us7000u5ua) | 199 km NW of Tobelo, Indonesia | **5.4** | 51.3 km | 12 Dec, 11:20 |
| [Greatest depth](https://earthquake.usgs.gov/earthquakes/eventpage/us6000uh77) | 268 km SSE of Tabiauan, Philippines | 5.3 | **544.1 km** | 9 Dec, 11:07 |

The deeper event occurred more than ten times as far below the surface. Magnitude measures event size. Depth measures how far below the surface the earthquake began.

</details>

## Launch the globe

Choose a setup below. The app includes imagery, fonts, Cesium workers and a starter database snapshot. Once dependencies are installed and the client is built, you can explore offline without provider keys.

<details>
<summary><b>Windows</b> · Start with a double-click</summary>

Install [Node.js 22.20 or later in the 22 series](https://nodejs.org/en/download) and [uv](https://docs.astral.sh/uv/getting-started/installation/). Clone the repository or [download the main branch](https://github.com/KRAZATEC/EARTH-2.0/archive/refs/heads/main.zip) and extract it.

Run [Start-Earth.cmd](Start-Earth.cmd) in the project folder. Leave the terminal running and open [the local globe](http://127.0.0.1:8210/). Press <kbd>Ctrl</kbd> + <kbd>C</kbd> in the terminal to stop the server.

</details>

<details>
<summary><b>Terminal</b> · macOS, Linux or Windows</summary>

Use Git, Node.js 22.20+ in the 22 series and [uv](https://docs.astral.sh/uv/getting-started/installation/). Skip the first two commands if you are already in the repository.

```sh
git clone https://github.com/KRAZATEC/EARTH-2.0.git
cd EARTH-2.0
uv sync --directory services --python 3.13 --frozen
npm ci --prefix apps/web
npm run build --prefix apps/web
uv run --directory services --frozen python -m uvicorn earth.api:app --host 127.0.0.1 --port 8210
```

Open [the local globe](http://127.0.0.1:8210/). The first run creates `earth.db` from the included snapshot. If you have Make, you can also use `make setup build serve` from the repository root.

</details>

<details>
<summary><b>GitHub Codespaces</b> · Build in a browser workspace</summary>

[Open the Codespaces setup page](https://github.com/codespaces/new?repo=1496115398&ref=main). Creating a codespace uses your account's compute and storage allowance. The [development container](.devcontainer/devcontainer.json) installs the dependencies and builds the client.

Run `make serve`, then open port **8210** in the [Ports panel](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace). Keep the port private. For the saved views below, replace `http://127.0.0.1:8210` with your forwarded address, keeping the query string.

</details>

## Saved views

These links open your **running local app**. Each sets the camera and relevant layers for a different question. The earthquake examples use the bundled snapshot so you can repeat them after a refresh.

| Explore | Open a preset | Try this |
| --- | --- | --- |
| Country profiles | [Japan](http://127.0.0.1:8210/?country=JPN&kind=&cam=138,36,6000000,0,-1.570796) · [Brazil](http://127.0.0.1:8210/?country=BRA&kind=&cam=-53,-12,9000000,0,-1.570796) | Compare the reporting years for population, GDP and life expectancy. |
| Natural hazards | [Tobelo M5.4](http://127.0.0.1:8210/?snapshot=usgs-ea1def187877fe8a&selected=us7000u5ua&mag=5&cam=126.57,2.8,3500000,0,-1.570796) · [Australian fires](http://127.0.0.1:8210/?country=AUS&kind=wildfires&snapshot=usgs-ea1def187877fe8a&cam=135,-22,8000000,0,-1.570796) | Inspect a source record, then play the timeline. |
| Population | [Lombok and Java](http://127.0.0.1:8210/?snapshot=usgs-ea1def187877fe8a&selected=us6000ugww&overlay=population&opacity=78&cam=112,-7.8,2800000,0,-1.570796) | Adjust opacity and click a land cell to read its 2020 density. |
| Climate | [1961–1990](http://127.0.0.1:8210/?kind=&country=&overlay=temperature&temp=1961-1990&cam=86,48,18000000,0,-1.570796) · [1991–2020](http://127.0.0.1:8210/?kind=&country=&overlay=temperature&temp=1991-2020&cam=86,48,18000000,0,-1.570796) | Compare the same 2° cell against the 1951–1980 baseline. |
| Surface water | [South Kalimantan](http://127.0.0.1:8210/?kind=&overlay=water&cam=114.75,-2.75,360000,0,-1.570796) | Find a gain and a loss between 1984–1999 and 2000–2021. |
| Interstate conflicts | [2020](http://127.0.0.1:8210/?country=IND&kind=&overlay=conflicts&year=2020&cam=54,38,18000000,0,-1.570796) · [2024](http://127.0.0.1:8210/?country=IND&kind=&overlay=conflicts&year=2024&cam=54,38,18000000,0,-1.570796) | Compare primary state participants and distinct global conflicts. |
| Trade and shipping | [Indonesia exports](http://127.0.0.1:8210/?kind=&overlay=trade&country=IDN&cam=115,13,18000000,0,-1.570796) · [Jakarta to Singapore](http://127.0.0.1:8210/?kind=&overlay=routes&pair=Jakarta%E2%80%93Singapore&cam=105,-2,1700000,0,-1.570796) | Compare bilateral export values with a modelled port route. The route carries no assigned trade value. |

<details>
<summary><b>Controls, sharing and data limits</b></summary>

- Press <kbd>/</kbd>, type a country name or code and press <kbd>Enter</kbd>. Press <kbd>Esc</kbd> to dismiss search. Turn off raster overlays to pick country outlines on the globe.
- Combine one hazard category with one context overlay. The list retains individual events even where nearby markers overlap. Without WebGL, use search, profiles and the list.
- **Share view** saves the camera, filters, selection, overlay, opacity, UTC window and earthquake release. Recipients need access to the same server and snapshot. Other layers use the installed catalogue edition.
- The pilot covers **242 countries and territories** with gaps in some indicators. Population covers Indonesia. Water covers part of South Kalimantan and uses a normalized index. Export data covers Indonesia, Japan, Brazil and India in 2020. The shipping paths are modelled. Historical vessel density is unavailable.
- The included feed is a snapshot. A stale label appears after 15 minutes without a fresh feed and check. [Refresh or roll back USGS](docs/runbook.md) and reopen the root URL to switch to the current release.

</details>

## Query the data

[Interactive API docs](http://127.0.0.1:8210/docs) · [Layer catalogue](http://127.0.0.1:8210/v1/layers) · [OpenAPI contract](contracts/openapi.json)

<details>
<summary><b>Reproduce the map above</b> · filter by bounds and magnitude</summary>

[Open the regional GeoJSON](http://127.0.0.1:8210/v1/events?snapshot=usgs-ea1def187877fe8a&bbox=95,-12,141,8&min_mag=4.5) or run this request. Coordinates are west, south, east, north.

```sh
curl "http://127.0.0.1:8210/v1/events?snapshot=usgs-ea1def187877fe8a&bbox=95,-12,141,8&min_mag=4.5"
```

Change `min_mag` to `5` to narrow the result from 19 features to six. Explicit UTC windows include the start and exclude the end.

</details>

<details>
<summary><b>Read a grid cell</b> · compare Jakarta with open ocean</summary>

[Jakarta](http://127.0.0.1:8210/v1/layers/population/sample?period=2020&lon=106.84&lat=-6.2) returns about **19,390 people/km²**. [Outside the grid](http://127.0.0.1:8210/v1/layers/population/sample?period=2020&lon=0&lat=0) returns a null value with `nodata` set to true.

```sh
curl "http://127.0.0.1:8210/v1/layers/population/sample?period=2020&lon=106.84&lat=-6.2"
```

</details>

<details>
<summary><b>Follow a record from source to screen</b> · architecture and tests</summary>

```mermaid
flowchart LR
  U[USGS weekly feed] --> V[Validate revisions]
  V --> DB[(SQLite or PostGIS)]
  DB --> A[FastAPI]
  C[Country and trade snapshots] --> A
  G[Numeric grids] --> T[Sample cells and render tiles]
  T --> A
  A --> R[React and TanStack Query]
  R --> E[CesiumJS globe]
```

| Component | Jump to source |
| --- | --- |
| Camera, layers and picking | [Globe](apps/web/src/globe/Globe.tsx) · [Geometry](apps/web/src/globe/geometry.ts) · [Saved state](apps/web/src/view.ts) |
| Data processing | [Prepare datasets](scripts/prepare.py) · [Earthquake ingest](services/earth/ingest.py) · [Raster sampling](services/earth/geo.py) |
| Storage and delivery | [Database](services/earth/db.py) · [API](services/earth/api.py) · [Docker Compose](infra/compose.yaml) |

Use `make dev` for hot reload. Run these checks after building the frontend.

```sh
npm test --prefix apps/web
uv run --directory services pytest -q
uv run --directory services playwright install chromium
uv run --directory services python ../tests/browser.py --standalone
```

The browser test runs on port 18210 with a separate SQLite database. To regenerate the README maps and banner from the included snapshots, run `uv run --directory services python ../scripts/readme_maps.py` and verify the challenge answers if the data changes.

</details>

## Sources and release status

The **14 December 2026 local pilot** uses NASA Blue Marble, Natural Earth, World Bank indicators, USGS, NASA EONET, WorldPop, GISTEMP, EC JRC/Google, UCDP/PRIO, UN Comtrade and SeaRoute Python. Public distribution rights review, user trials, load tests and recovery drills remain open.

[Methods and credits](docs/sources.md) · [Input checksums](catalog/inputs.json) · [Operations and recovery](docs/runbook.md) · [Report an issue](https://github.com/KRAZATEC/EARTH-2.0/issues/new) · [Back to the map ↑](#explore-the-map)
