-- Run this in Supabase SQL Editor once.
-- Then set env vars in your host (Koyeb / Render / Heroku):
--   SUPABASE_URL = https://<your-project>.supabase.co
--   SUPABASE_KEY = <service_role key>   (NOT anon — server side only)

create table if not exists public.subscriptions (
    user_id          text primary key,
    expiration_date  text not null,
    plan             text default 'premium',
    created_at       timestamptz default now()
);

create table if not exists public.allowed_channels (
    channel_id  text primary key,
    added_by    text,
    created_at  timestamptz default now()
);

create table if not exists public.admins (
    user_id   text primary key,
    added_at  timestamptz default now()
);

create table if not exists public.cookies (
    domain        text primary key,
    cookies_text  text not null,
    updated_at    timestamptz default now()
);

-- Grants for service_role (the key we use)
grant all on public.subscriptions    to service_role;
grant all on public.allowed_channels to service_role;
grant all on public.admins           to service_role;
grant all on public.cookies          to service_role;

-- RLS: bot uses service_role which bypasses RLS, but enable for safety
alter table public.subscriptions    enable row level security;
alter table public.allowed_channels enable row level security;
alter table public.admins           enable row level security;
alter table public.cookies          enable row level security;
