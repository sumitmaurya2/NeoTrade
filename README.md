# NeoTrade - Mini Financial Data Platform

### Jarnox Internship Assessment Project

A full-stack financial intelligence platform featuring mock NSE stock data, a FastAPI REST backend, and a real-time dashboard.

## Project Structure

```text
finplatform/
|- backend/
|  `- main.py
|- data/
|  |- companies.json
|  |- generate_data.py
|  `- stocks.csv
|- frontend/
|  `- index.html
|- Dockerfile
|- docker-compose.yml
|- requirements.txt
`- README.md
```

## Local Run

```bash
pip install -r requirements.txt
python data/generate_data.py
uvicorn backend.main:app --reload --port 8000
```

Open `http://localhost:8000`.

## Docker Run

```bash
docker compose up --build
```

Open `http://localhost:8000`.

## Deployment

The app now deploys as a single service:

- `/` serves the dashboard
- `/healthz` is the health check
- `/companies`, `/data/{symbol}`, `/summary/{symbol}`, `/compare`, `/top-movers`, and `/sector-heatmap` serve the API

### Render / Railway / similar platforms

Use:

```bash
Build command: pip install -r requirements.txt && python data/generate_data.py
Start command: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

If your platform does not inject `$PORT`, use `8000`.

### Docker

```bash
docker build -t neotrade .
docker run -p 8000:8000 neotrade
```

## API Endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/` | Dashboard UI |
| GET | `/healthz` | Health check |
| GET | `/companies` | All companies with latest price and change |
| GET | `/data/{symbol}?days=30` | OHLCV and metrics for last N days |
| GET | `/summary/{symbol}` | 52W high/low, averages, best and worst day |
| GET | `/compare?symbol1=INFY&symbol2=TCS&days=30` | Comparison and correlation |
| GET | `/top-movers` | Top 3 gainers and losers |
| GET | `/sector-heatmap` | Avg return and sentiment by sector |
