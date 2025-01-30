# Use a more recent Python version for better performance
FROM python:3.10.8-slim-buster

# Update and install necessary system dependencies
RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    musl-dev \
    ffmpeg \
    aria2 \
    python3-pip \
    wget \
    curl \
    unzip \
    libnss3 \
    libgdk-pixbuf2.0-0 \
    libxss1 \
    libappindicator3-1 \
    libindicator7 \
    libnspr4 \
    libx11-xcb1 \
    libasound2 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libgtk-3-0 \
    libgbm-dev \
    libxcomposite1 \
    libxrandr2 \
    libxkbcommon0 \
    libpango-1.0-0 \
    libcairo2 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container
WORKDIR /app

# Copy all project files
COPY . /app/

# Install all required Python dependencies in a single step
RUN pip3 install --no-cache-dir -r requirements.txt \
    && pip3 install --no-cache-dir pytube yt-dlp selenium cloudscraper \
    && pip3 install --no-cache-dir -U yt-dlp

# Install Chrome and ChromeDriver
RUN curl -sSL https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -o google-chrome.deb && \
    dpkg -i google-chrome.deb || apt --fix-broken install -y && \
    rm google-chrome.deb

# Set the path to Chrome binary for Selenium
ENV CHROME_BIN="/usr/bin/google-chrome-stable"

# Install ChromeDriver using the webdriver manager
RUN pip3 install --no-cache-dir webdriver-manager

# Set environment variables
ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"

# Run Gunicorn in the background and start the main Python script
CMD gunicorn app:app --daemon && python3 main.py
