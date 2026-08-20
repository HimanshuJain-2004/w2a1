-- Initialize Task API Database Schema for PostgreSQL

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    done BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Stretch Goal: Index on title and done for query performance optimization
CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title);
CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks(done);

-- Seed initial tasks if table is empty
INSERT INTO tasks (title, done)
SELECT seed.title, seed.done
FROM (
    VALUES 
        ('Buy milk', false),
        ('Do W3 assignment', false),
        ('Learn SQL', false),
        ('Master Docker Compose', true),
        ('Connect PostgreSQL Repository', true)
) AS seed(title, done)
WHERE NOT EXISTS (SELECT 1 FROM tasks LIMIT 1);
