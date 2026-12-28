PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    project_type TEXT NOT NULL
        CHECK (project_type IN ('grain_spawn', 'pre_inoculated')),
    species TEXT NOT NULL,
    strain TEXT,
    start_date TEXT NOT NULL,
    inoculation_date TEXT,
    grain TEXT,
    substrate TEXT,
    temperature REAL
);

CREATE TABLE IF NOT EXISTS jars (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL,
    jar_number INTEGER NOT NULL CHECK (jar_number > 0),

    FOREIGN KEY (project_id)
        REFERENCES projects(id) ON DELETE CASCADE,

    UNIQUE(project_id, jar_number)
);

CREATE TABLE IF NOT EXISTS boxes (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL,
    box_number INTEGER NOT NULL CHECK (box_number > 0),
    description TEXT,

    FOREIGN KEY (project_id)
        REFERENCES projects(id) ON DELETE CASCADE,

    UNIQUE(project_id, box_number)
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL,
    event_type TEXT NOT NULL
        CHECK (event_type IN (
            'break_and_shake',
            'spawn_to_bulk',
            'fruiting_conditions',
            'harvest',
            'drying'
        )),
    event_date TEXT NOT NULL,
    notes TEXT,

    FOREIGN KEY (project_id)
        REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS break_and_shake (
    event_id INTEGER PRIMARY KEY,
    jar_id INTEGER NOT NULL,

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE,

    FOREIGN KEY (jar_id)
        REFERENCES jars(id)
);

CREATE TABLE IF NOT EXISTS spawn_to_bulk (
    event_id INTEGER PRIMARY KEY,
    jar_id INTEGER NOT NULL,
    box_id INTEGER NOT NULL,

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE,

    FOREIGN KEY (jar_id)
        REFERENCES jars(id),

    FOREIGN KEY (box_id)
        REFERENCES boxes(id)
);

CREATE TABLE IF NOT EXISTS fruiting_conditions (
    event_id INTEGER PRIMARY KEY,
    box_id INTEGER NOT NULL UNIQUE,
    temperature REAL,

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE,

    FOREIGN KEY (box_id)
        REFERENCES boxes(id)
);

CREATE TABLE IF NOT EXISTS drying (
    event_id INTEGER PRIMARY KEY,
    dry_weight REAL NOT NULL CHECK (dry_weight >= 0),

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS harvests (
    event_id INTEGER PRIMARY KEY,
    box_id INTEGER NOT NULL,
    fresh_weight REAL CHECK (fresh_weight >= 0),
    drying_id INTEGER,

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE,

    FOREIGN KEY (box_id)
        REFERENCES boxes(id),

    FOREIGN KEY (drying_id)
        REFERENCES drying(event_id)
);

CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    caption TEXT,

    FOREIGN KEY (event_id)
        REFERENCES events(id) ON DELETE CASCADE
);