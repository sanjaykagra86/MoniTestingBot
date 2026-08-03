FROM python:3.12-slim

RUN apt-get update -y && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    build-essential \
    python3-dev \
    libffi-dev \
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

# Deno (preferred solver runtime, used with --remote-components ejs:github)
ENV DENO_INSTALL=/usr/local
RUN curl -fsSL https://deno.land/install.sh | sh -s -- -y --no-modify-path || true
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
RUN mkdir -p /root/.cache/yt-dlp-ejs/0.8.0 \
    && curl -fL --retry 5 --retry-delay 2 \
       https://github.com/yt-dlp/ejs/releases/download/0.8.0/yt.solver.lib.min.js \
       -o /root/.cache/yt-dlp-ejs/0.8.0/yt.solver.lib.min.js

ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"
ENV POT_PORT=4416

# PO token server must be up before the bot starts downloading
CMD ["sh", "-c", "node /opt/bgutil/server/build/main.js --port ${POT_PORT:-4416} & gunicorn --timeout 300 --workers 1 --threads 2 app:app & exec python3 main.py"]
