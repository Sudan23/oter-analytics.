# Docker Troubleshooting & Manual Run Instructions

The Docker Daemon seems to be unresponsive or crashed, preventing us from starting the PostgreSQL database.

## 1. Fix Docker
Please check your Docker Desktop application:
- Is it running?
- Try restarting it.
- Verify in terminal: `docker info`

## 2. Run PostgreSQL
Once Docker is running, verify you can start the database:
```bash
docker run -d -p 5433:5432 -e POSTGRES_PASSWORD=postgres --name postgres postgres:15-alpine
```

## 3. Run the Scraper
The scraper is already configured to connect to this Docker instance (port 5433).
```bash
python scrape_rupandehi.py
```

## Alternative: Local PostgreSQL
If Docker continues to fail, you can use a local PostgreSQL installation:
1. `brew install postgresql`
2. `brew services start postgresql`
3. Create user/db: `createuser -s postgres`
4. Run scraper with local URI:
   ```bash
   python scrape_rupandehi.py --postgres-uri "postgresql://postgres@localhost:5432/postgres"
   ```
