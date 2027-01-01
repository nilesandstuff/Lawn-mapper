-- The co-op maintenance site. Safe to run again.
-- A column added to a table that has shipped needs an ALTER in migrations.sql as well.

CREATE TABLE IF NOT EXISTS houses (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL
);
-- The real names are typed in on the site. They are not kept in this repository.
INSERT OR IGNORE INTO houses (id, name) VALUES (1, 'House 1'), (2, 'House 2');

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  pass TEXT NOT NULL,
  house_id INTEGER NOT NULL REFERENCES houses(id),
  officer INTEGER NOT NULL DEFAULT 0,
  active INTEGER NOT NULL DEFAULT 1,
  mail_daily INTEGER NOT NULL DEFAULT 1,
  mail_urgent INTEGER NOT NULL DEFAULT 1,
  digest_at INTEGER NOT NULL DEFAULT 0,
  created INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
  hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);

-- kind: 'join' makes an account, 'reset' sets a new password for user_id,
-- 'first' makes the first officer and names the houses
CREATE TABLE IF NOT EXISTS invites (
  id INTEGER PRIMARY KEY,
  hash TEXT NOT NULL UNIQUE,
  kind TEXT NOT NULL,
  house_id INTEGER REFERENCES houses(id),
  officer INTEGER NOT NULL DEFAULT 0,
  user_id INTEGER REFERENCES users(id),
  max_uses INTEGER,
  uses INTEGER NOT NULL DEFAULT 0,
  expires INTEGER NOT NULL,
  created_by INTEGER REFERENCES users(id),
  created INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS attempts (
  who TEXT NOT NULL,
  at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS attempts_who ON attempts(who, at);

-- house_id NULL means both houses, here and below
CREATE TABLE IF NOT EXISTS notices (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  title TEXT NOT NULL,
  body TEXT NOT NULL DEFAULT '',
  photo TEXT,
  pinned INTEGER NOT NULL DEFAULT 0,
  urgent INTEGER NOT NULL DEFAULT 0,
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS purchases (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  item TEXT NOT NULL,
  store TEXT NOT NULL DEFAULT '',
  cents INTEGER NOT NULL,
  bought TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '',
  photo TEXT,
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS chores (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  title TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  assignee INTEGER REFERENCES users(id),
  due TEXT,
  repeats TEXT NOT NULL DEFAULT '',
  done INTEGER,
  done_by INTEGER REFERENCES users(id),
  next_id INTEGER,
  urgent INTEGER NOT NULL DEFAULT 0,
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS polls (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  question TEXT NOT NULL,
  multi INTEGER NOT NULL DEFAULT 0,
  show_names INTEGER NOT NULL DEFAULT 0,
  closes TEXT,
  closed INTEGER NOT NULL DEFAULT 0,
  urgent INTEGER NOT NULL DEFAULT 0,
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS problems (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  title TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  photo TEXT,
  urgent INTEGER NOT NULL DEFAULT 0,
  note TEXT NOT NULL DEFAULT '',
  fixed INTEGER,
  fixed_by INTEGER REFERENCES users(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);
-- status: open, approved, done or rejected. reset: why its votes were last
-- cleared ('price' or 'officer'). done_by is names, as not everyone has an account. low_cents: the lowest cost since its votes began.
CREATE TABLE IF NOT EXISTS projects (
  id INTEGER PRIMARY KEY,
  house_id INTEGER REFERENCES houses(id),
  title TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  cents INTEGER NOT NULL,
  low_cents INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  reason TEXT NOT NULL DEFAULT '',
  reset TEXT NOT NULL DEFAULT '',
  decided INTEGER,
  done_at INTEGER,
  done_on TEXT,
  done_by TEXT NOT NULL DEFAULT '',
  decided_by INTEGER REFERENCES users(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  created INTEGER NOT NULL
);
-- One row for each project on each person's ranked list, lowest pos first.
CREATE TABLE IF NOT EXISTS project_votes (
  user_id INTEGER NOT NULL REFERENCES users(id),
  project_id INTEGER NOT NULL REFERENCES projects(id),
  pos INTEGER NOT NULL,
  PRIMARY KEY (user_id, project_id)
);
-- A vote to reject a project as written. The note is for the officers of the
-- house it is for. anon: the name is kept (one vote each) but never shown.
-- old: the votes have been reset since, so it is not counted anymore.
CREATE TABLE IF NOT EXISTS project_against (
  project_id INTEGER NOT NULL REFERENCES projects(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  note TEXT NOT NULL,
  anon INTEGER NOT NULL DEFAULT 0,
  old INTEGER NOT NULL DEFAULT 0,
  created INTEGER NOT NULL,
  PRIMARY KEY (project_id, user_id)
);
CREATE TABLE IF NOT EXISTS reconsiders (
  project_id INTEGER NOT NULL REFERENCES projects(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  note TEXT NOT NULL DEFAULT '',
  created INTEGER NOT NULL,
  PRIMARY KEY (project_id, user_id)
);
CREATE TABLE IF NOT EXISTS poll_options (
  id INTEGER PRIMARY KEY,
  poll_id INTEGER NOT NULL REFERENCES polls(id),
  label TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS options_poll ON poll_options(poll_id);
CREATE TABLE IF NOT EXISTS votes (
  poll_id INTEGER NOT NULL REFERENCES polls(id),
  option_id INTEGER NOT NULL REFERENCES poll_options(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  PRIMARY KEY (option_id, user_id)
);
CREATE INDEX IF NOT EXISTS votes_poll ON votes(poll_id, user_id);
