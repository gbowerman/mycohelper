from database import get_connection


def create_project(
    name,
    project_type,
    species,
    strain,
    start_date,
    inoculation_date,
    grain,
    substrate,
    temperature,
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO projects (
                name,
                project_type,
                species,
                strain,
                start_date,
                inoculation_date,
                grain,
                substrate,
                temperature
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                project_type,
                species,
                strain,
                start_date,
                inoculation_date,
                grain,
                substrate,
                temperature,
            ),
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


def get_projects():
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, name, species, strain, start_date
            FROM projects
            ORDER BY start_date DESC, id DESC
            """
        )

        return cursor.fetchall()

    finally:
        connection.close()

def delete_project(project_id: int) -> bool:
    """
    Delete a project by its database ID.

    Returns True if a project was deleted, or False if no
    matching project exists.
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM projects WHERE id = ?",
            (project_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def get_project(project_id: int) -> dict | None:
    """Retrieve all editable fields for a project."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                id,
                name,
                project_type,
                species,
                strain,
                start_date,
                inoculation_date,
                grain,
                substrate,
                temperature
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [description[0] for description in cursor.description]

        return dict(zip(columns, row))

    finally:
        connection.close()


def update_project(
    project_id: int,
    name: str,
    project_type: str,
    species: str,
    strain: str | None,
    start_date: str,
    inoculation_date: str | None,
    grain: str | None,
    substrate: str | None,
    temperature: float | None,
) -> bool:
    """
    Update a project's editable fields without changing its identity.

    Returns True if the project exists, False otherwise.
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE projects
            SET
                name = ?,
                project_type = ?,
                species = ?,
                strain = ?,
                start_date = ?,
                inoculation_date = ?,
                grain = ?,
                substrate = ?,
                temperature = ?
            WHERE id = ?
            """,
            (
                name,
                project_type,
                species,
                strain,
                start_date,
                inoculation_date,
                grain,
                substrate,
                temperature,
                project_id,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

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
