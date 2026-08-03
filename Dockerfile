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
# Without node/deno, YouTube's n/sig challenge cannot be solved and yt-dlp
# reports "Requested format is not available" for every video.
ENV NODE_VERSION=22.14.0
RUN curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz \
    && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
    && rm /tmp/node.tar.xz \
    && node --version && npm --version

# Deno (preferred solver runtime, used with --remote-components ejs:github)
ENV DENO_INSTALL=/usr/local
RUN curl -fsSL https://deno.land/install.sh | sh -s -- -y --no-modify-path || true
ENV PATH="/usr/local/bin:${PATH}"

COPY . /app/
WORKDIR /app/

RUN pip install --upgrade pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir pytube selenium cloudscraper \
    && pip install --no-cache-dir -U git+https://github.com/yt-dlp/yt-dlp.git \
    && pip install --no-cache-dir -U bgutil-ytdlp-pot-provider || true

# Pre-download the challenge solver components so the first download is fast
RUN (yt-dlp --remote-components ejs:github --simulate "https://www.youtube.com/watch?v=BaW_jenozKc" \
     || yt-dlp --remote-components ejs:npm --simulate "https://www.youtube.com/watch?v=BaW_jenozKc" \
     || true)

ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"

CMD ["sh", "-c", "yt-dlp -U || true && gunicorn app:app & python3 main.py"]
