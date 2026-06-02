# MoniTestingBot — Supabase Update (Setup Guide)

## What changed

The bot now stores **everything** in Supabase:
- Premium users (`subscriptions`)
- Admins (`admins`) — promoted by the owner
- Allowed channels (`allowed_channels`) — each row remembers who added it
- Cookies for YouTube / Instagram (`cookies`)

No more `subscription_data.txt`, `channels_data.json`, `premium_users.txt`,
`subscriptions.json`, etc. Delete them — they are not used anymore.

The 7 duplicate `read_subscription_data()` functions in `main.py` (which
all read from different local files) have been collapsed into a single
Supabase-backed wrapper, so **every** command now talks to the database.

## Updated files (in this zip)
- `vars.py`             — adds `OWNER_ID`, `SUPABASE_URL`, `SUPABASE_KEY`
- `db.py`               — full Supabase storage layer (no file fallback)
- `main.py`             — all admin/premium/channel commands rewritten
- `SUPABASE_SCHEMA.sql` — DB schema + grants

Replace these 4 files in your existing repo and redeploy.

## Step 1 — Supabase project

1. Go to https://supabase.com → create a new project (free tier is fine).
2. Open **SQL Editor** → paste the contents of `SUPABASE_SCHEMA.sql` → **Run**.
3. Open **Project Settings → API**, copy:
   - `Project URL`                → `SUPABASE_URL`
   - `service_role` secret key    → `SUPABASE_KEY`  ⚠️ **NOT the anon key**

## Step 2 — Environment variables

Set these on your host (Koyeb / Render / Heroku → *Environment Variables*):

| Variable        | Value                                       |
|-----------------|---------------------------------------------|
| `API_ID`        | your Telegram API id                        |
| `API_HASH`      | your Telegram API hash                      |
| `BOT_TOKEN`     | bot token from @BotFather                   |
| `OWNER_ID`      | **your** Telegram user id (super-admin)     |
| `SUPABASE_URL`  | from step 1                                 |
| `SUPABASE_KEY`  | service_role key from step 1                |

`OWNER_ID` is the only super-admin. The owner can promote/demote admins
with `/add_admin` and `/remove_admin`. Admins can manage premium users,
channels, and cookies — but cannot demote other admins.

## Step 3 — Install dependency

`supabase>=2.0.0` is already in `requirements.txt`. Just redeploy.

## Step 4 — Verify it works

Send these in DM:
- `/myplan`            → should say "You are the OWNER".
- `/add_admin 12345`   → promote an admin (owner only).
- `/admins`            → list owner + admins.
- `/adduser 999 2025-12-31` → add a premium user.
- `/users`             → list premium users.
- In a group: `/id` then `/add_channel -100xxx` → record the channel.
- `/allowed_channels`  → see who added what.
- `/cookies` / `/instacookies` → upload Netscape OR JSON cookies (auto-converted).

Open Supabase → **Table Editor** → confirm rows appear in `subscriptions`,
`admins`, `allowed_channels`, `cookies`.

## Behaviour notes

- Removing a user with `/removeuser` **also deletes their added channels**.
- Removing an admin with `/remove_admin` **also deletes their added channels**.
- The owner cannot be removed or demoted.
- `/moni` and `/stop` are untouched — they just read allowed channels from
  Supabase now.
- Non-premium users get a consistent, friendly message
  (`NOT_PREMIUM_MSG` in `main.py`).
