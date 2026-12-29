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