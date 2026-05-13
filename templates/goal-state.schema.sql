create table if not exists goals (
  id integer primary key,
  title text not null,
  source_path text not null,
  created_at text not null default current_timestamp,
  updated_at text not null default current_timestamp
);

create table if not exists capabilities (
  local_id text primary key,
  title text not null,
  description text not null default '',
  status text not null default 'open',
  source_path text not null default 'GOAL.md',
  updated_at text not null default current_timestamp,
  check (status in ('open', 'in_progress', 'blocked', 'verified', 'dropped'))
);

create table if not exists acceptance_items (
  local_id text primary key,
  capability_id text,
  title text not null,
  status text not null default 'open',
  evidence text not null default '',
  source_path text not null default 'GOAL.md',
  updated_at text not null default current_timestamp,
  check (status in ('open', 'in_progress', 'blocked', 'verified', 'dropped')),
  foreign key (capability_id) references capabilities(local_id)
);

create table if not exists progress_events (
  id integer primary key,
  local_id text,
  status text not null default 'open',
  summary text not null,
  evidence text not null default '',
  created_at text not null default current_timestamp,
  check (status in ('open', 'in_progress', 'blocked', 'verified', 'dropped'))
);

create table if not exists blockers (
  id integer primary key,
  local_id text,
  summary text not null,
  status text not null default 'open',
  created_at text not null default current_timestamp,
  check (status in ('open', 'in_progress', 'blocked', 'verified', 'dropped'))
);

create table if not exists state_refs (
  key text primary key,
  value text not null,
  updated_at text not null default current_timestamp
);
