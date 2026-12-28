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