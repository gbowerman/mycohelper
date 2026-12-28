import os
import sqlite3
from pathlib import Path


SCHEMA_VERSION = 1


def get_data_directory():
    local_app_data = os.environ.get("LOCALAPPDATA")

    if not local_app_data:
        raise RuntimeError("LOCALAPPDATA is not defined")

    data_dir = Path(local_app_data) / "MycoHelper" / "data"

    data_dir.mkdir(parents=True, exist_ok=True)

    return data_dir


def get_database_path():
    return get_data_directory() / "myco.db"


def get_connection():
    connection = sqlite3.connect(get_database_path())

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    database_path = get_database_path()

    schema_path = Path(__file__).resolve().parent / "schema.sql"

    connection = get_connection()

    try:
        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        if version == 0:
            schema = schema_path.read_text(encoding="utf-8")

            connection.executescript(schema)

            connection.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

            connection.commit()

        elif version != SCHEMA_VERSION:
            raise RuntimeError(
                f"Unsupported database version: {version}"
            )

    finally:
        connection.close()

    return database_path
