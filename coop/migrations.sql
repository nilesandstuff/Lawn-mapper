-- Columns added to tables that had already shipped. Each is run on every
-- deploy; one that is already there is skipped. Keep schema.sql the same.
ALTER TABLE users ADD COLUMN mail_daily INTEGER NOT NULL DEFAULT 1;
ALTER TABLE users ADD COLUMN mail_urgent INTEGER NOT NULL DEFAULT 1;
ALTER TABLE users ADD COLUMN digest_at INTEGER NOT NULL DEFAULT 0;
ALTER TABLE notices ADD COLUMN urgent INTEGER NOT NULL DEFAULT 0;
ALTER TABLE chores ADD COLUMN urgent INTEGER NOT NULL DEFAULT 0;
ALTER TABLE polls ADD COLUMN urgent INTEGER NOT NULL DEFAULT 0;
ALTER TABLE projects ADD COLUMN done_at INTEGER;
ALTER TABLE projects ADD COLUMN done_on TEXT;
ALTER TABLE projects ADD COLUMN done_by TEXT NOT NULL DEFAULT '';
