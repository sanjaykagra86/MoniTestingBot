# Use a more recent Python version for better performance
FROM python:3.10.8-slim-buster

# Update and install necessary system dependencies
RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends gcc libffi-dev musl-dev ffmpeg aria2 python3-pip \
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

# Set environment variables
ENV COOKIES_FILE_PATH="/app/youtube_cookies.txt"

# Run Gunicorn in the background and start the main Python script
CMD gunicorn app:app --daemon && python3 main.py
