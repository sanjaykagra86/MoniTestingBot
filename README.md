# MoniTestingBot 🤖✨
### *The Ultimate 24/7 Headless Text & JSON Response Media Downloader Bot for Telegram*

**MoniTestingBot** is a next-generation Telegram Bot built in Python using Pyrogram. It is designed to parse `.txt` link files, automatically resolve both direct URLs (YouTube, Instagram, Drive, Classplus, VisionIAS, PDFs) and dynamic JSON API endpoints, extract matching course contents (videos & PDFs), normalize them, and upload them securely to Telegram groups, channels, or private chats.

---

## 🚀 Key Features

### 1. ⚡ Double-Mode Auto Detection (Direct & API)
- **JSON APIs:** Detects API endpoints dynamically. Fetches, parses, and extracts matched items.
- **Direct Fallback:** If the URL is a direct media file, a YouTube link, or not an API, it bypasses JSON parsing completely to download the target file directly without any errors.

### 2. 🎯 Strict & Word-Based Same Title Matching
- Prevents downloading full courses for a single text line.
- Cleans and compares `.txt` line titles with JSON metadata.
- **Single-Item Logic:** Downloads exactly **one video** and **at most one matching PDF** (class notes) per text line, ensuring zero waste of server bandwidth, time, or data!

### 3. 🖼️ Pillow Custom Thumbnail Normalization
- Supports custom photo uploads and direct image URLs.
- Automatically processes any uploaded photo or uncompressed image file (PNG/JPEG/WEBP) using the **Pillow (PIL)** library.
- Normalizes, crops, and resizes thumbnails to a lightweight, compliant **JPEG format** (`320x320` limits) to prevent Telegram API upload crashes.
- Works perfectly for both **Video uploads** and **PDF document uploads**!

### 4. 🍪 Dynamic Supabase Cookies Synchronization & Auto-Converter
- Features a **Netscape Auto-Converter** inside `/cookies` and `/instacookies`. If you upload JSON cookies (default browser extensions format), the bot converts them to Netscape format dynamically!
- Syncs Netscape cookies with **Supabase Database** in the cloud. Even if the Koyeb/Render ephemeral filesystem restarts, your cookies survive and are loaded automatically!

### 5. 🛡️ 3-Step Fail-Safe YouTube Bypass Chain
YouTube frequently updates its anti-bot algorithms. To combat this, the bot uses a sequential auto-retry bypass loop:
- **Step 1:** Tries to download with selected resolution & user cookies.
- **Step 2:** If blocked, tries **WITHOUT cookies** to bypass expired cookie 403 blocks.
- **Step 3:** If still blocked, tries with **format "best"** and **WITHOUT cookies** to ensure fallback.
- Mimics browsers perfectly by injecting custom referer headers and using `ios` player client.

### 6. 🛑 Instant Process Control (`/stop`)
- Actively monitors custom stop flags per chat in both the outer links loop and nested download items loops.
- Halts the task instantly upon receiving the `/stop` command, releasing resources immediately.

### 7. 🔄 Automatic `yt-dlp` Upgrades on Boot
- Upgrades `yt-dlp` to its absolute latest nightly/daily release automatically every single time the server boots or restarts. Never worry about manual hotfix updates again!

### 8. 🌐 Dynamic PO_TOKEN Support
- Automatically extracts the `PO_TOKEN` from your Koyeb environment variables (if set) and injects it dynamically into `yt-dlp` extractor arguments, bypassing the toughest YouTube bot-detection algorithms on datacenter IPs.

---

## ⚡ High-Speed Download Optimizations

To deliver maximum possible download speeds on cloud servers like Koyeb, the bot uses two highly optimized downloading mechanisms:

### 1. 📂 Concurrent HLS Fragment Downloading (`--concurrent-fragments 16`)
- Rozgar and other link generators use segmented `.m3u8` (HLS) streaming links.
- By default, downloading is done part-by-part sequentially. We have injected `--concurrent-fragments 16` which downloads up to **16 parts in parallel**!
- This makes `.m3u8` video downloading up to **800% (8x) faster**!

### 2. 🚀 Aria2c Multi-Thread Splitting (`-x 16 -s 16`)
- Generates up to **16 split connections per file** with a split size of 1MB (`-k 1M`) and maximum 32 connections limit.
- Pulls chunk pieces simultaneously from the server at maximum network bandwidth, bypassing any ISP download limits.

---

## 🛠️ Bot Commands

| Command | Category | Description |
| :--- | :--- | :--- |
| `/start` | Public | Welcome banner with interactive menu buttons (restored just above `/moni`). |
| `/moni` | Premium | Start processing a `.txt` file containing titles and links. |
| `/stop` | Premium | Instantly halt a running batch. |
| `/cookies` | Admin | Upload and sync YouTube cookies (auto-converts JSON to Netscape). |
| `/instacookies` | Admin | Upload and sync Instagram cookies (auto-converts JSON to Netscape). |
| `/adduser` | Admin | `/adduser <user_id> <expiry_date>` |
| `/removeuser` | Admin | Remove premium access for a specific user ID. |
| `/users` | Admin | List all registered premium users and connection status. |
| `/add_channel` | Admin | Register a group/channel for auto-forwarding. |
| `/remove_channel`| Admin | Unregister a group/channel. |

---

## 🌐 Deployment & Configuration

The bot is fully optimized for containerized environments such as **Koyeb**, **Render**, or **Heroku** using the included `Dockerfile` and `Procfile`.

### Environment Variables (ENV)

Set these variables in your deployment dashboard:

```env
API_ID=your_telegram_api_id
API_HASH=your_telegram_api_hash
BOT_TOKEN=your_telegram_bot_token
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_service_role_secret_key
PO_TOKEN=your_manually_extracted_youtube_po_token (Optional)
```

### Database Schema (Supabase)
Run the SQL queries in `SUPABASE_SCHEMA.sql` inside your Supabase SQL Editor once to set up tables for subscriptions, allowed channels, and persistent cookies.

---

## 🤝 Contribution & Support
Developed with ♥️ by **[SanjayKagra86](https://github.com/sanjaykagra86)**.
For updates and help, join **[All Courses Online](https://t.me/All_Courses_Online)** or contact the developer on Telegram **[@sanjaykagra86](https://t.me/sanjaykagra86)**.
