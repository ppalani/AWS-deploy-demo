# People Directory (Flask + PostgreSQL)

A deliberately small Flask app used for practicing AWS deployments. One page lists
people from a PostgreSQL `people` table, with sorting, an add form and delete buttons.
Age and age range are calculated in Python and are not stored.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Flask app (routes, DB access, age calculation) |
| `templates/index.html` | Single page UI (Bootstrap from CDN) |
| `schema.sql` | Creates the `people` table and seeds 8 rows if it is empty. Safe to re-run. |
| `requirements.txt` | Python dependencies |

## Configuration

All settings come from environment variables. Nothing is hardcoded.

| Variable | Required | Description |
|----------|----------|-------------|
| `DB_HOST` | yes* | PostgreSQL host. If unset, the app shows a "Welcome" page. |
| `DB_NAME` | yes | Database name |
| `DB_USER` | yes | Database user |
| `DB_PASSWORD` | yes | Database password |
| `DB_PORT` | no | Defaults to `5432` |
| `PORT` | no | HTTP port, defaults to `8080`. The app listens on `0.0.0.0`. |
| `SECRET_KEY` | no | Flask session key for flash messages. Random per process if unset. |

The app runs `schema.sql` automatically the first time it connects, so a fresh database
works without a manual step. You can also run it yourself (see below).

If the database cannot be reached, the full error is written to the log and the page
shows "Database connection failed".

## Test locally with PostgreSQL in Docker

1. Start PostgreSQL:

   ```bash
   docker run -d --name people-db \
     -e POSTGRES_DB=peopledb \
     -e POSTGRES_USER=appuser \
     -e POSTGRES_PASSWORD=localpass \
     -p 5432:5432 \
     postgres:16
   ```

2. (Optional) Load the schema manually. The app also does this on its own:

   ```bash
   docker exec -i people-db psql -U appuser -d peopledb < schema.sql
   ```

   Running it again does not duplicate the sample rows.

3. Install dependencies and run the app:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

   export DB_HOST=localhost DB_NAME=peopledb DB_USER=appuser DB_PASSWORD=localpass
   python app.py
   ```

4. Open http://localhost:8080.

### Other things to try

- **Welcome page:** `unset DB_HOST` and restart the app.
- **Connection failure:** `docker stop people-db` and reload the page. The page shows
  "Database connection failed" and the terminal shows the full error.
- **Check data directly:** `docker exec -it people-db psql -U appuser -d peopledb -c 'SELECT * FROM people;'`

### Clean up

```bash
docker rm -f people-db
```
