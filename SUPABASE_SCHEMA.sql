-- ===================================================================
--  MoniTestingBot — Supabase schema
--  Run this ONCE in the Supabase SQL Editor.
--  Then set on your host:
--      SUPABASE_URL = https://<your-project>.supabase.co
--      SUPABASE_KEY = <service_role key>     (NOT anon)
--      OWNER_ID     = <your Telegram user id>
-- ===================================================================

-- Premium / subscribed users
create table if not exists public.subscriptions (
    user_id          text primary key,
    expiration_date  text not null default '',
    plan             text default 'premium',
    created_at       timestamptz default now()
);

-- Bot admins (owner is implicit via OWNER_ID env var — not stored here)
create table if not exists public.admins (
    user_id   text primary key,
    added_at  timestamptz default now()
);

-- Channels / groups where the bot may run /moni and /stop
create table if not exists public.allowed_channels (
    channel_id  text primary key,
    added_by    text,
    created_at  timestamptz default now()
);
create index if not exists idx_allowed_channels_added_by
    on public.allowed_channels (added_by);

-- Cookies (YouTube, Instagram, ...)
create table if not exists public.cookies (
    domain        text primary key,
    cookies_text  text not null,
    updated_at    timestamptz default now()
);

-- ---------------------------------------------------------------
-- Grants — bot uses the service_role key, which already bypasses
-- RLS, but we still grant explicitly so the Data API works too.
-- We DO NOT grant any access to anon / authenticated:
-- this data is bot-internal and must never be exposed via the
-- public Data API.
-- ---------------------------------------------------------------
grant all on public.subscriptions    to service_role;
grant all on public.admins           to service_role;
grant all on public.allowed_channels to service_role;
grant all on public.cookies          to service_role;

alter table public.subscriptions    enable row level security;
alter table public.admins           enable row level security;
alter table public.allowed_channels enable row level security;
alter table public.cookies          enable row level security;
