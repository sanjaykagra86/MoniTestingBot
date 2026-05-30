# Use Python 3.10.8 slim-bullseye as the base image
FROM python:3.10.8-slim-bullseye

# Install system dependencies and clean up in one RUN command
RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends gcc libffi-dev musl-dev libcurl4-openssl-dev curl ffmpeg aria2 python3-pip \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy the application code into the container
COPY . /app/
WORKDIR /app/

# Install Python dependencies
RUN pip3 install --no-cache-dir --upgrade pip setuptools wheel \
    && pip3 install --no-cache-dir --prefer-binary -r requirements.txt \
    && pip3 install --no-cache-dir pytube yt-dlp selenium cloudscraper

# Set environment variable for cookies file path
ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"
ENV API_ID="25773625"
ENV API_HASH="137dc2742789fc81191a9bf7a25ff922"
ENV BOT_TOKEN="7622803010:AAGTSmy5ItzGMn7p9Py5Fm5osYp93q-mbTk"

# Use a shell script to run multiple commands
CMD ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:${PORT:-8000} & python3 main.py"]
