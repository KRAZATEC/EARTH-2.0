import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import BigInteger, Column, Float, ForeignKey, MetaData, String, Table, create_engine, text

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATA = ROOT / "catalog"


def load(name):
    return json.loads((DATA / f"{name}.json").read_bytes())


def now():
    return int(time.time() * 1000)


engine = create_engine(os.getenv("DATABASE_URL") or f"sqlite:///{ROOT}/earth.db", pool_pre_ping=True)
metadata = MetaData()
releases = Table(
    "releases",
    metadata,
    Column("id", String, primary_key=True),
    Column("generated", BigInteger, index=True),
    Column("checked", BigInteger),
    Column("checksum", String),
)
events = Table(
    "events",
    metadata,
    Column("key", String, primary_key=True),
    Column("external", String, index=True),
    Column("updated", BigInteger),
    Column("observed", BigInteger, index=True),
    Column("lon", Float, index=True),
    Column("lat", Float, index=True),
    Column("depth", Float),
    Column("mag", Float),
    Column("place", String),
    Column("url", String),
    Column("status", String),
)
members = Table(
    "members",
    metadata,
    Column("release", ForeignKey("releases.id"), primary_key=True),
    Column("event", ForeignKey("events.key"), primary_key=True),
)
runs = Table(
    "runs",
    metadata,
    Column("id", String, primary_key=True),
    Column("at", BigInteger),
    Column("result", String),
    Column("release", String),
)
current = Table(
    "published",
    metadata,
    Column("source", String, primary_key=True),
    Column("release", ForeignKey("releases.id")),
)


def migrate(conn):
    metadata.create_all(conn)
    if conn.dialect.name == "postgresql":
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS epicentres ON events USING gist (ST_SetSRID(ST_MakePoint(lon,lat),4326))"
            )
        )


def published(conn, rid=None):
    target = rid or conn.scalar(
        current.select().with_only_columns(current.c.release).where(current.c.source == "usgs")
    )
    return conn.execute(releases.select().where(releases.c.id == target)).mappings().first()
