# Latest Python
FROM python:3.13-slim

RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
       gcc \
       libffi-dev \
       ffmpeg \
       aria2 \
       git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY . /app/
WORKDIR /app/

RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir --prefer-binary -r requirements.txt \
    && pip install --no-cache-dir pytube selenium cloudscraper \
    && pip install --no-cache-dir -U git+https://github.com/yt-dlp/yt-dlp.git

ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"

CMD ["sh", "-c", "yt-dlp -U || true && gunicorn app:app & python3 main.py"]
