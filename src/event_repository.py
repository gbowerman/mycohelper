from database import get_connection


def get_events(project_id: int) -> list[tuple]:
    """
    Retrieve cultivation events for a project, newest first.

    Returns:
        (id, event_date, event_type, jar_number,
         box_number, details, notes)
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                e.id,
                e.event_date,
                e.event_type,

                COALESCE(
                    bj.jar_number,
                    sj.jar_number
                ) AS jar_number,

                COALESCE(
                    sb.box_number,
                    fb.box_number,
                    hb.box_number
                ) AS box_number,

                CASE e.event_type
                    WHEN 'fruiting_conditions'
                        THEN CASE
                            WHEN fc.temperature IS NOT NULL
                            THEN printf('%.1f °C', fc.temperature)
                            ELSE ''
                        END

                    WHEN 'harvest'
                        THEN CASE
                            WHEN h.fresh_weight IS NOT NULL
                            THEN printf('%.1f g fresh', h.fresh_weight)
                            ELSE ''
                        END
                    WHEN 'drying'
                        THEN printf('%.1f g dry', d.dry_weight)
                    ELSE ''
                END AS details,

                e.notes

            FROM events e

            LEFT JOIN break_and_shake bs
                ON bs.event_id = e.id

            LEFT JOIN jars bj
                ON bj.id = bs.jar_id

            LEFT JOIN spawn_to_bulk st
                ON st.event_id = e.id

            LEFT JOIN jars sj
                ON sj.id = st.jar_id

            LEFT JOIN boxes sb
                ON sb.id = st.box_id

            LEFT JOIN fruiting_conditions fc
                ON fc.event_id = e.id

            LEFT JOIN boxes fb
                ON fb.id = fc.box_id

            LEFT JOIN harvests h
                ON h.event_id = e.id

            LEFT JOIN boxes hb
                ON hb.id = h.box_id

            LEFT JOIN drying d
                ON d.event_id = e.id

            WHERE e.project_id = ?

            ORDER BY e.event_date DESC, e.id DESC
            """,
            (project_id,),
        )

        return cursor.fetchall()

    finally:
        connection.close()


def add_break_and_shake(
    project_id: int,
    jar_id: int,
    event_date: str,
    notes: str | None = None,
) -> int:
    """
    Record a break-and-shake event for a jar.

    Both database records are created in one transaction.
    Returns the new event ID.
    """
    connection = get_connection()

    try:
        # Ensure the jar belongs to the specified project.
        jar = connection.execute(
            """
            SELECT id
            FROM jars
            WHERE id = ? AND project_id = ?
            """,
            (jar_id, project_id),
        ).fetchone()

        if jar is None:
            raise ValueError(
                "The selected jar does not belong to this project."
            )

        cursor = connection.execute(
            """
            INSERT INTO events (
                project_id,
                event_type,
                event_date,
                notes
            )
            VALUES (?, 'break_and_shake', ?, ?)
            """,
            (project_id, event_date, notes),
        )

        event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO break_and_shake (event_id, jar_id)
            VALUES (?, ?)
            """,
            (event_id, jar_id),
        )

        connection.commit()

        return event_id

    except Exception:
        # Prevent a partially created event if either insert fails.
        connection.rollback()
        raise

    finally:
        connection.close()


def add_spawn_to_bulk(
    project_id: int,
    jar_id: int,
    box_id: int,
    event_date: str,
    notes: str | None = None,
) -> int:
    """
    Record a transfer from a grain jar to a fruiting box.

    Multiple jars may contribute to the same box.
    Both event records are created in one transaction.
    """
    connection = get_connection()

    try:
        # Validate both units belong to the specified project.
        jar = connection.execute(
            """
            SELECT id FROM jars
            WHERE id = ? AND project_id = ?
            """,
            (jar_id, project_id),
        ).fetchone()

        box = connection.execute(
            """
            SELECT id FROM boxes
            WHERE id = ? AND project_id = ?
            """,
            (box_id, project_id),
        ).fetchone()

        if jar is None or box is None:
            raise ValueError(
                "The selected jar or box does not belong to this project."
            )

        cursor = connection.execute(
            """
            INSERT INTO events (
                project_id,
                event_type,
                event_date,
                notes
            )
            VALUES (?, 'spawn_to_bulk', ?, ?)
            """,
            (project_id, event_date, notes),
        )

        event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO spawn_to_bulk (
                event_id,
                jar_id,
                box_id
            )
            VALUES (?, ?, ?)
            """,
            (event_id, jar_id, box_id),
        )

        connection.commit()

        return event_id

    except Exception:
        # Avoid leaving an event without its jar-to-box association.
        connection.rollback()
        raise

    finally:
        connection.close()


def add_fruiting_conditions(
    project_id: int,
    box_id: int,
    event_date: str,
    temperature: float | None = None,
    notes: str | None = None,
) -> int:
    """
    Record the initial fruiting conditions for a box.

    A box may have only one initial fruiting event.
    """
    connection = get_connection()

    try:
        box = connection.execute(
            """
            SELECT id FROM boxes
            WHERE id = ? AND project_id = ?
            """,
            (box_id, project_id),
        ).fetchone()

        if box is None:
            raise ValueError(
                "The selected box does not belong to this project."
            )

        existing = connection.execute(
            """
            SELECT event_id
            FROM fruiting_conditions
            WHERE box_id = ?
            """,
            (box_id,),
        ).fetchone()

        if existing:
            raise ValueError(
                "Fruiting conditions have already been started for this box."
            )

        cursor = connection.execute(
            """
            INSERT INTO events (
                project_id, event_type, event_date, notes
            )
            VALUES (?, 'fruiting_conditions', ?, ?)
            """,
            (project_id, event_date, notes),
        )

        event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO fruiting_conditions (
                event_id, box_id, temperature
            )
            VALUES (?, ?, ?)
            """,
            (event_id, box_id, temperature),
        )

        connection.commit()
        return event_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def add_harvest(
    project_id: int,
    box_id: int,
    event_date: str,
    fresh_weight: float | None = None,
    notes: str | None = None,
) -> int:
    """
    Record a harvest from a fruiting box.

    Multiple harvests are permitted for the same box.
    Fresh weight is optional and recorded in grams.
    """
    connection = get_connection()

    try:
        box = connection.execute(
            """
            SELECT id FROM boxes
            WHERE id = ? AND project_id = ?
            """,
            (box_id, project_id),
        ).fetchone()

        if box is None:
            raise ValueError(
                "The selected box does not belong to this project."
            )

        if fresh_weight is not None and fresh_weight < 0:
            raise ValueError("Fresh weight cannot be negative.")

        cursor = connection.execute(
            """
            INSERT INTO events (
                project_id, event_type, event_date, notes
            )
            VALUES (?, 'harvest', ?, ?)
            """,
            (project_id, event_date, notes),
        )

        event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO harvests (
                event_id, box_id, fresh_weight
            )
            VALUES (?, ?, ?)
            """,
            (event_id, box_id, fresh_weight),
        )

        connection.commit()
        return event_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_undried_harvests(project_id: int) -> list[tuple]:
    """
    Retrieve harvests that have not been assigned to a drying event.

    Returns:
        (event_id, event_date, box_number, fresh_weight)
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                h.event_id,
                e.event_date,
                b.box_number,
                h.fresh_weight

            FROM harvests h

            JOIN events e
                ON e.id = h.event_id

            JOIN boxes b
                ON b.id = h.box_id

            WHERE e.project_id = ?
              AND h.drying_id IS NULL

            ORDER BY e.event_date DESC, e.id DESC
            """,
            (project_id,),
        )

        return cursor.fetchall()

    finally:
        connection.close()


def add_drying(
    project_id: int,
    harvest_ids: list[int],
    event_date: str,
    dry_weight: float,
    notes: str | None = None,
) -> int:
    """
    Create a drying event and associate selected harvests with it.

    All changes are committed together, preventing partially
    recorded drying sessions.
    """
    if not harvest_ids:
        raise ValueError("Select at least one harvest.")

    if dry_weight < 0:
        raise ValueError("Dry weight cannot be negative.")

    connection = get_connection()

    try:
        # Confirm every selected harvest belongs to this project
        # and has not already been assigned to another drying event.
        placeholders = ",".join("?" for _ in harvest_ids)

        cursor = connection.execute(
            f"""
            SELECT h.event_id
            FROM harvests h
            JOIN events e ON e.id = h.event_id
            WHERE e.project_id = ?
              AND h.drying_id IS NULL
              AND h.event_id IN ({placeholders})
            """,
            [project_id, *harvest_ids],
        )

        valid_ids = {row[0] for row in cursor.fetchall()}

        if valid_ids != set(harvest_ids):
            raise ValueError(
                "One or more harvests are invalid or already dried."
            )

        cursor = connection.execute(
            """
            INSERT INTO events (
                project_id, event_type, event_date, notes
            )
            VALUES (?, 'drying', ?, ?)
            """,
            (project_id, event_date, notes),
        )

        drying_event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO drying (event_id, dry_weight)
            VALUES (?, ?)
            """,
            (drying_event_id, dry_weight),
        )

        connection.executemany(
            """
            UPDATE harvests
            SET drying_id = ?
            WHERE event_id = ?
            """,
            [
                (drying_event_id, harvest_id)
                for harvest_id in harvest_ids
            ],
        )

        connection.commit()

        return drying_event_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_event(event_id: int) -> bool:
    """
    Delete a cultivation event and its dependent database records.

    Drying events release their harvests before deletion.
    Harvests already assigned to drying sessions cannot be deleted.

    Returns True if the event was deleted.
    """
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT event_type
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            return False

        event_type = event[0]

        if event_type == "harvest":
            drying = connection.execute(
                """
                SELECT drying_id
                FROM harvests
                WHERE event_id = ?
                """,
                (event_id,),
            ).fetchone()

            if drying and drying[0] is not None:
                raise ValueError(
                    "This harvest belongs to a drying session. "
                    "Delete the drying event first."
                )

        if event_type == "drying":
            # Release harvests before removing their drying session.
            connection.execute(
                """
                UPDATE harvests
                SET drying_id = NULL
                WHERE drying_id = ?
                """,
                (event_id,),
            )

        # The schema's ON DELETE CASCADE removes event-specific
        # records and photo metadata when the common event is deleted.
        cursor = connection.execute(
            "DELETE FROM events WHERE id = ?",
            (event_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_event(event_id: int) -> dict | None:
    """Retrieve an event's editable common fields."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, project_id, event_type, event_date, notes
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [description[0] for description in cursor.description]

        return dict(zip(columns, row))

    finally:
        connection.close()


def update_event(
    event_id: int,
    event_date: str,
    notes: str | None,
) -> bool:
    """
    Update an event's date and notes without changing its identity.

    Returns True if the event exists, False otherwise.
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE events
            SET event_date = ?, notes = ?
            WHERE id = ?
            """,
            (event_date, notes, event_id),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def get_event_measurement(event_id: int) -> float | None:
    """
    Retrieve the measurement associated with an event.

    Returns the temperature for fruiting events, fresh weight
    for harvests, or dry weight for drying events.

    Returns None when the measurement is absent.
    """
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT event_type
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            raise ValueError("Event not found.")

        event_type = event[0]

        queries = {
            "fruiting_conditions": """
                SELECT temperature
                FROM fruiting_conditions
                WHERE event_id = ?
            """,
            "harvest": """
                SELECT fresh_weight
                FROM harvests
                WHERE event_id = ?
            """,
            "drying": """
                SELECT dry_weight
                FROM drying
                WHERE event_id = ?
            """,
        }

        if event_type not in queries:
            return None

        row = connection.execute(
            queries[event_type],
            (event_id,),
        ).fetchone()

        if row is None:
            raise ValueError("Event details not found.")

        return row[0]

    finally:
        connection.close()


def update_event_measurement(
    event_id: int,
    measurement: float | None,
) -> bool:
    """
    Update an event-specific measurement without changing
    the event's identity or relationships.

    Fruiting temperature and harvest weight may be NULL.
    Dry weight is required.
    """
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT event_type
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            return False

        event_type = event[0]

        if measurement is not None and measurement < 0:
            raise ValueError("Measurement cannot be negative.")

        if event_type == "drying" and measurement is None:
            raise ValueError("Dry weight is required.")

        queries = {
            "fruiting_conditions": """
                UPDATE fruiting_conditions
                SET temperature = ?
                WHERE event_id = ?
            """,
            "harvest": """
                UPDATE harvests
                SET fresh_weight = ?
                WHERE event_id = ?
            """,
            "drying": """
                UPDATE drying
                SET dry_weight = ?
                WHERE event_id = ?
            """,
        }

        if event_type not in queries:
            raise ValueError(
                "This event type does not have an editable measurement."
            )

        cursor = connection.execute(
            queries[event_type],
            (measurement, event_id),
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_event_associations(event_id: int) -> dict:
    """Retrieve the jar and box IDs associated with an event."""
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT event_type
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            raise ValueError("Event not found.")

        event_type = event[0]

        queries = {
            "break_and_shake": """
                SELECT jar_id, NULL AS box_id
                FROM break_and_shake
                WHERE event_id = ?
            """,
            "spawn_to_bulk": """
                SELECT jar_id, box_id
                FROM spawn_to_bulk
                WHERE event_id = ?
            """,
            "fruiting_conditions": """
                SELECT NULL AS jar_id, box_id
                FROM fruiting_conditions
                WHERE event_id = ?
            """,
            "harvest": """
                SELECT NULL AS jar_id, box_id
                FROM harvests
                WHERE event_id = ?
            """,
        }

        if event_type not in queries:
            return {"jar_id": None, "box_id": None}

        row = connection.execute(
            queries[event_type],
            (event_id,),
        ).fetchone()

        if row is None:
            raise ValueError("Event details not found.")

        return {
            "jar_id": row[0],
            "box_id": row[1],
        }

    finally:
        connection.close()


def update_event_details(
    event_id: int,
    event_date: str,
    notes: str | None,
    measurement: float | None = None,
    jar_id: int | None = None,
    box_id: int | None = None,
) -> bool:
    """
    Update an event and its type-specific details atomically.

    Validates that selected cultivation units belong to the
    event's project before changing any associations.
    """
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT project_id, event_type
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            return False

        project_id, event_type = event

        # Validate the new jar belongs to the same project.
        if jar_id is not None:
            jar = connection.execute(
                """
                SELECT id FROM jars
                WHERE id = ? AND project_id = ?
                """,
                (jar_id, project_id),
            ).fetchone()

            if jar is None:
                raise ValueError(
                    "The selected jar does not belong to this project."
                )

        # Validate the new box belongs to the same project.
        if box_id is not None:
            box = connection.execute(
                """
                SELECT id FROM boxes
                WHERE id = ? AND project_id = ?
                """,
                (box_id, project_id),
            ).fetchone()

            if box is None:
                raise ValueError(
                    "The selected box does not belong to this project."
                )

        connection.execute(
            """
            UPDATE events
            SET event_date = ?, notes = ?
            WHERE id = ?
            """,
            (event_date, notes, event_id),
        )

        if event_type == "break_and_shake":
            connection.execute(
                """
                UPDATE break_and_shake
                SET jar_id = ?
                WHERE event_id = ?
                """,
                (jar_id, event_id),
            )

        elif event_type == "spawn_to_bulk":
            connection.execute(
                """
                UPDATE spawn_to_bulk
                SET jar_id = ?, box_id = ?
                WHERE event_id = ?
                """,
                (jar_id, box_id, event_id),
            )

        elif event_type == "fruiting_conditions":
            connection.execute(
                """
                UPDATE fruiting_conditions
                SET box_id = ?, temperature = ?
                WHERE event_id = ?
                """,
                (box_id, measurement, event_id),
            )

        elif event_type == "harvest":
            connection.execute(
                """
                UPDATE harvests
                SET box_id = ?, fresh_weight = ?
                WHERE event_id = ?
                """,
                (box_id, measurement, event_id),
            )

        elif event_type == "drying":
            if measurement is None:
                raise ValueError("Dry weight is required.")

            connection.execute(
                """
                UPDATE drying
                SET dry_weight = ?
                WHERE event_id = ?
                """,
                (measurement, event_id),
            )

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
