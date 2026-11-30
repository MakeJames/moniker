PRAGMA foreign_keys = OFF;

BEGIN IMMEDIATE;

CREATE TABLE names_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    enabled INTEGER NOT NULL DEFAULT 1
        CHECK(enabled IN (0, 1))
);

INSERT INTO names_new (
    name,
    description,
    enabled
)
SELECT
    name,
    description,
    enabled
FROM names
ORDER BY name;


CREATE TABLE tags_new (
    name_id INTEGER NOT NULL,
    tag TEXT NOT NULL,

    PRIMARY KEY (name_id, tag),

    FOREIGN KEY (name_id)
        REFERENCES names_new(id)
        ON DELETE CASCADE
);

INSERT INTO tags_new (
    name_id,
    tag
)
SELECT
    new_name.id,
    tags.tag
FROM tags
JOIN names_new AS new_name
  ON new_name.name = tags.name;

CREATE TABLE name_sources_new (
    name_id INTEGER NOT NULL,
    source_title TEXT NOT NULL,
    source_type TEXT NOT NULL,

    PRIMARY KEY (
        name_id,
        source_title,
        source_type
    ),

    FOREIGN KEY (name_id)
        REFERENCES names_new(id)
        ON DELETE CASCADE,

    FOREIGN KEY (
        source_title,
        source_type
    )
        REFERENCES sources (
            title,
            type
        )
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

INSERT INTO name_sources_new (
    name_id,
    source_title,
    source_type
)
SELECT
    new_name.id,
    name_sources.source_title,
    name_sources.source_type
FROM name_sources
JOIN names_new AS new_name
  ON new_name.name = name_sources.name;


CREATE TABLE name_events_new (
    name_id INTEGER NOT NULL,
    assigned_to TEXT,
    event TEXT NOT NULL,
    state TEXT NOT NULL,
    occurred_at TEXT NOT NULL,

    PRIMARY KEY (
        name_id,
        occurred_at
    ),

    FOREIGN KEY (name_id)
        REFERENCES names_new(id)
        ON DELETE RESTRICT,

    CHECK (
           (event = 'created'   AND state = 'available')
        OR (event = 'allocated' AND state = 'allocated')
        OR (event = 'reserved'  AND state = 'reserved')
        OR (event = 'released'  AND state = 'available')
    )
);

INSERT INTO name_events_new (
    name_id,
    assigned_to,
    event,
    state,
    occurred_at
)
SELECT
    new_name.id,
    name_events.assigned_to,
    name_events.event,
    name_events.state,
    name_events.occurred_at
FROM name_events
JOIN names_new AS new_name
  ON new_name.name = name_events.name;



DROP TABLE name_sources;
DROP TABLE tags;
DROP TABLE name_events;
DROP TABLE names;

ALTER TABLE names_new RENAME TO names;
ALTER TABLE tags_new RENAME TO tags;
ALTER TABLE name_sources_new RENAME TO name_sources;
ALTER TABLE name_events_new RENAME TO name_events;

CREATE INDEX tags_by_tag
ON tags(tag);

CREATE INDEX name_sources_by_source
ON name_sources (
    source_title,
    source_type,
    name_id
);

CREATE INDEX name_events_latest
ON name_events (
    name_id,
    occurred_at DESC
);


CREATE TRIGGER name_events_prevent_update
BEFORE UPDATE ON name_events
BEGIN
    SELECT RAISE(
        ABORT,
        'name_events is append-only'
    );
END;

CREATE TRIGGER name_events_prevent_delete
BEFORE DELETE ON name_events
BEGIN
    SELECT RAISE(
        ABORT,
        'name_events is append-only'
    );
END;

PRAGMA user_version = 5;
