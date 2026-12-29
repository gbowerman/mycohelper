from database import get_connection


def get_jars(project_id: int) -> list[tuple]:
    """
    Retrieve all jars belonging to a project.

    Returns tuples containing:
        (id, jar_number)
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, jar_number
            FROM jars
            WHERE project_id = ?
            ORDER BY jar_number
            """,
            (project_id,),
        )

        return cursor.fetchall()

    finally:
        connection.close()


def add_jar(project_id: int) -> int:
    """
    Add a numbered jar to a cultivation project.

    The next jar number is one greater than the highest
    existing number within the project.

    Returns the new jar's number.
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT COALESCE(MAX(jar_number), 0) + 1
            FROM jars
            WHERE project_id = ?
            """,
            (project_id,),
        )

        next_number = cursor.fetchone()[0]

        connection.execute(
            """
            INSERT INTO jars (project_id, jar_number)
            VALUES (?, ?)
            """,
            (project_id, next_number),
        )

        connection.commit()

        return next_number

    finally:
        connection.close()


def remove_jar(jar_id: int) -> bool:
    """
    Remove a jar if it has no associated cultivation events.

    Returns True if jar was removed, False if it does not exist.

    Raises ValueError if jar has associated events.
    """
    connection = get_connection()

    try:
        # Check for events that reference this jar.
        event_count = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM break_and_shake WHERE jar_id = ?)
                +
                (SELECT COUNT(*) FROM spawn_to_bulk WHERE jar_id = ?)
            """,
            (jar_id, jar_id),
        ).fetchone()[0]

        if event_count > 0:
            raise ValueError(
                "This jar has cultivation events and cannot be removed."
            )

        cursor = connection.execute(
            "DELETE FROM jars WHERE id = ?",
            (jar_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def add_box(project_id: int, description: str | None = None) -> int:
    """
    Add a numbered fruiting box to a cultivation project.

    Box numbers are unique within each project.
    Returns the new box's number.
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT COALESCE(MAX(box_number), 0) + 1
            FROM boxes
            WHERE project_id = ?
            """,
            (project_id,),
        )

        next_number = cursor.fetchone()[0]

        connection.execute(
            """
            INSERT INTO boxes (
                project_id,
                box_number,
                description
            )
            VALUES (?, ?, ?)
            """,
            (project_id, next_number, description),
        )

        connection.commit()

        return next_number

    finally:
        connection.close()


def remove_box(box_id: int) -> bool:
    """
    Remove a box only if it has no associated cultivation events.

    Returns True if the box was removed, or False if it does not exist.

    Raises ValueError if the box has associated events.
    """
    connection = get_connection()

    try:
        # Check all event tables that reference a box.
        event_count = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM spawn_to_bulk WHERE box_id = ?)
                +
                (SELECT COUNT(*) FROM fruiting_conditions WHERE box_id = ?)
                +
                (SELECT COUNT(*) FROM harvests WHERE box_id = ?)
            """,
            (box_id, box_id, box_id),
        ).fetchone()[0]

        if event_count > 0:
            raise ValueError(
                "This box has cultivation events and cannot be removed."
            )

        cursor = connection.execute(
            "DELETE FROM boxes WHERE id = ?",
            (box_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def get_boxes(project_id: int) -> list[tuple]:
    """
    Retrieve all fruiting boxes belonging to a project.

    Returns tuples containing:
        (id, box_number, description)
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, box_number, description
            FROM boxes
            WHERE project_id = ?
            ORDER BY box_number
            """,
            (project_id,),
        )

        return cursor.fetchall()

    finally:
        connection.close()