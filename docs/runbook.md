# Local operations

The default SQLite database stores earthquake revisions, snapshot membership, fetch outcomes and the active release. The smaller context layers use local catalogue files. FastAPI reads numeric grids and generates cached 256 px EPSG:4326 tiles with a north origin and two columns at zoom zero.

## Optional PostGIS

Run `docker compose -f infra/compose.yaml up -d --wait db storage`. Copy .env.example to .env and use the PostgreSQL URL in the comment. Run `uv run --directory services alembic upgrade head` followed by `uv run --directory services python -m earth.ingest seed`. The migration creates the extension and GiST index. MinIO is provided for development. Grids remain local.

Stop the local server before running the containerised application with `docker compose -f infra/compose.yaml --profile pilot up -d --build`. The credentials in Compose are for local use only.

## Refresh and rollback

Run `uv run --directory services python -m earth.ingest refresh` for one check. For recurring checks run `uv run --directory services python -m earth.ingest schedule` in a separate terminal. Stop with Ctrl+C. Use one writer. The standalone launcher does not start a scheduler.

The importer archives the weekly feed in raw/usgs, validates all records and atomically publishes membership. A failed import retains the previous release. The stale warning appears after 15 minutes without a fresh generation or successful check. Reopen the root URL for the current release. Shared links stay pinned.

Inspect history with `SELECT id, generated, checked FROM releases ORDER BY generated DESC` and `SELECT * FROM runs ORDER BY at DESC`. Times are Unix milliseconds. Stop refreshes before running `uv run --directory services python -m earth.ingest rollback RELEASE_ID`. Local releases are retained until explicitly removed. Missing releases return 410.

Back up the database with writers stopped, the matching catalogue, private archive and app build. Restore to a separate directory and check the release, a country profile and a known pixel. For PostGIS use pg_dump and pg_restore to a separate database. Keep the previous app and grids together. Only the installed raster edition is served. Configure access controls, rate limits, monitoring, off-host backups and TLS before public deployment.
