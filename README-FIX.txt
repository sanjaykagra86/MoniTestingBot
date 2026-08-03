YouTube download fix (Aug 2026)
================================
Kya galat tha:
1. yt-dlp 2026.06+ ko YouTube ke n/sig challenge solve karne ke liye ek
   EXTERNAL JS runtime (node ya deno) chahiye. Server par node/deno nahi tha,
   isliye saare adaptive formats drop ho jaate the ->
   "Requested format is not available".
2. Cookieless android_vr/tv_simply clients Koyeb/Render jaise datacenter IP par
   hamesha block hote hain -> "Sign in to confirm you're not a bot".

Kya fix hua:
- main.py: auto JS-runtime bootstrap (system deno/node warna portable Deno
  ./.runtime me download) + naya fallback chain (cookies+EJS pehle,
  formats=missing_pot, cookieless app clients last).
- core.py: har YouTube command me --remote-components auto-inject.
- Dockerfile: Node 22 + Deno install, solver components pre-download,
  optional bgutil PO-token plugin.

Optional env vars: PO_TOKEN, YT_VISITOR_DATA, POT_PROVIDER_URL

Files replace karke redeploy karo (Docker image rebuild zaroori hai).
