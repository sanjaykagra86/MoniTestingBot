FROM python:3.12-slim

RUN apt-get update -y && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    build-essential \
    python3-dev \
    libffi-dev \
    chromium \
    chromium-driver \
    ffmpeg \
    aria2 \
    git \
    curl \
    ca-certificates \
    xz-utils \
    unzip \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ---- JS runtimes required by yt-dlp's YouTube challenge solver (EJS) ----
ENV NODE_VERSION=22.14.0
RUN curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz \
    && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
    && rm /tmp/node.tar.xz \
    && node --version && npm --version

# Deno (preferred solver runtime, used with --remote-components ejs:github).
# Installed from the release zip - install.sh silently no-ops on some builders,
# which left the image WITHOUT a JS runtime and every YouTube download failed
# with "Requested format is not available".
RUN set -eux; \
    arch="$(uname -m)"; \
    case "$arch" in \
      aarch64|arm64) target=aarch64-unknown-linux-gnu ;; \
      *) target=x86_64-unknown-linux-gnu ;; \
    esac; \
    curl -fsSL --retry 5 --retry-delay 2 \
      "https://github.com/denoland/deno/releases/latest/download/deno-${target}.zip" -o /tmp/deno.zip; \
    unzip -o /tmp/deno.zip -d /usr/local/bin; \
    rm /tmp/deno.zip; \
    chmod +x /usr/local/bin/deno; \
    deno --version
ENV PATH="/usr/local/bin:${PATH}"

# ---- bgutil PO Token provider server (fixes "Sign in to confirm you're not a
# ---- bot" and "Requested format is not available" on Koyeb/datacenter IPs) ----
RUN git clone --depth 1 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git /opt/bgutil \
    && cd /opt/bgutil/server \
    && npm install --no-audit --no-fund \
    && npx tsc \
    && test -f /opt/bgutil/server/build/main.js

COPY . /app/
WORKDIR /app/

RUN pip install --upgrade pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir pytube selenium cloudscraper \
    && pip install --no-cache-dir -U git+https://github.com/yt-dlp/yt-dlp.git \
    && pip install --no-cache-dir -U bgutil-ytdlp-pot-provider

# Cache the EJS solver library at image-build time. Runtime downloads from
# GitHub can stall/fail on a fresh Koyeb instance and contributed to exit 255.
# The version is resolved from the LATEST ejs release instead of a hardcoded
# 0.8.0, otherwise yt-dlp ignores the cache and re-downloads at runtime.
RUN set -eux; \
    ver="$(curl -fsSL https://api.github.com/repos/yt-dlp/ejs/releases/latest \
           | grep -m1 '"tag_name"' | cut -d'"' -f4)"; \
    mkdir -p "/root/.cache/yt-dlp-ejs/${ver}"; \
    curl -fL --retry 5 --retry-delay 2 \
      "https://github.com/yt-dlp/ejs/releases/download/${ver}/yt.solver.lib.min.js" \
      -o "/root/.cache/yt-dlp-ejs/${ver}/yt.solver.lib.min.js"; \
    test -s "/root/.cache/yt-dlp-ejs/${ver}/yt.solver.lib.min.js"

ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"
ENV CHROME_BIN="/usr/bin/chromium"
ENV CHROMEDRIVER_PATH="/usr/bin/chromedriver"
ENV POT_PORT=4416

# PO token server must be up before the bot starts downloading
RUN node --version && deno --version && chromium --version && chromedriver --version && yt-dlp --version

CMD ["sh", "-c", "node /opt/bgutil/server/build/main.js --port ${POT_PORT:-4416} & gunicorn --timeout 300 --workers 1 --threads 2 app:app & exec python3 main.py"]
