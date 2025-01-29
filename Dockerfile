FROM python:3.10.8-slim-buster

# Install necessary dependencies
RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    musl-dev \
    ffmpeg \
    aria2 \
    libsm6 \
    libxext6 \
    python3-pip \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY . /app/
WORKDIR /app/

# Install Python dependencies
RUN pip3 install --upgrade pip setuptools
RUN pip3 install -r requirements.txt
RUN pip3 install ffmpeg-python opencv-python pytube yt-dlp selenium cloudscraper
RUN pip3 install --no-cache-dir moviepy

# Set environment variable for cookies
ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"

# Start Gunicorn and your Python app in the background
CMD gunicorn app:app & python3 main.py
