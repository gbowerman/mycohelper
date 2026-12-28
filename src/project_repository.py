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
