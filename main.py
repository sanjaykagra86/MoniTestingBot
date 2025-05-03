import os
import re
import sys
import json
import time
import aiohttp
import asyncio
import requests
import subprocess
import urllib.parse
import yt_dlp
import cloudscraper
import datetime
import ffmpeg
import logging 
import string
import html
import jwt
import base64
import wget
import youtube_dl

from datetime import datetime, timezone, timedelta
from pytube import Playlist
from yt_dlp import YoutubeDL
import yt_dlp as youtube_dl
import core as helper
from utils import progress_bar
from vars import API_ID, API_HASH, BOT_TOKEN
from aiohttp import ClientSession
from pyromod import listen
from subprocess import getstatusoutput
from pytube import YouTube
from aiohttp import web
from core import *
from urllib.parse import urlparse, parse_qs
from bs4 import BeautifulSoup

from playwright.async_api import async_playwright
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import undetected_chromedriver as uc
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait
from pyrogram.errors.exceptions.bad_request_400 import StickerEmojiInvalid
from pyrogram.types.messages_and_media import message
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery

# Initialize the bot
bot = Client(
    "bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

API_ID    = os.environ.get("API_ID", "25773625")
API_HASH  = os.environ.get("API_HASH", "137dc2742789fc81191a9bf7a25ff922")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "7832919263:AAErMbCTcdG7UNDxSUGGkMbufqZLrJISyas") 

# Define aiohttp routes
routes = web.RouteTableDef()

@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.json_response("https://text-leech-bot-for-render.onrender.com/")

async def web_server():
    web_app = web.Application(client_max_size=30000000)
    web_app.add_routes(routes)
    return web_app

async def start_bot():
    await bot.start()
    print("Bot is up and running")

async def stop_bot():
    await bot.stop()

async def main():
    if WEBHOOK:
        # Start the web server
        app_runner = web.AppRunner(await web_server())
        await app_runner.setup()
        site = web.TCPSite(app_runner, "0.0.0.0", PORT)
        await site.start()
        print(f"Web server started on port {PORT}")

    # Start the bot
    await start_bot()

    # Keep the program running
    try:
        while True:
            await bot.polling()  # Run forever, or until interrupted
    except (KeyboardInterrupt, SystemExit):
        await stop_bot()
  
import random

# Inline keyboard for start command
keyboard = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(text="📞 Contact", url="https://t.me/sanjaykagra86"),
            InlineKeyboardButton(text="🛠️ Help", url="https://t.me/All_Courses_Online"),
        ],
        [
            InlineKeyboardButton(text="🪄 Updates Channel", url="https://t.me/All_Courses_Online"),
        ],
    ]
)

# Inline keyboard for busy status
Busy = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(text="📞 Contact", url="https://t.me/sanjaykagra86"),
            InlineKeyboardButton(text="🛠️ Help", url="https://t.me/All_Courses_Online"),
        ],
        [
            InlineKeyboardButton(text="🪄 Updates Channel", url="https://t.me/All_Courses_Online"),
        ],
    ]
)

               

# Image URLs for the random image feature
image_urls = [
    "https://i.ibb.co/Cw3FBh2/file-6821.jpg",
    "https://i.ibb.co/0JZyYVR/file-6822.jpg",
    "https://i.ibb.co/84TxbPw/file-6823.jpg",
    "https://i.ibb.co/HXKXdmm/file-6824.jpg",
    "https://i.ibb.co/fxmB5nT/file-6825.jpg",
    "https://i.ibb.co/N2WM92x/file-6826.jpg",
    "https://i.ibb.co/KswjCH5/file-6828.jpg",
    # Add more image URLs as needed
]


#=========HTML PAGE======


# Define directory paths for download and output files
DOWNLOAD_DIR = 'downloads/'
OUTPUT_DIR = 'output_html/'

# Ensure directories exist
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Function to convert .txt to a stylish HTML
def txt_to_html(txt_file_path, output_html_path):
    with open(txt_file_path, 'r', encoding='utf-8') as txt_file:
        content = txt_file.read()

    # Stylish HTML structure
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Converted HTML Page</title>
        <style>
            body {{
                font-family: 'Arial', sans-serif;
                background-color: #f1f3f5;
                margin: 0;
                padding: 0;
                color: #2f3542;
            }}
            header {{
                background-color: #8e44ad;
                color: white;
                text-align: center;
                padding: 20px 0;
                font-size: 28px;
                font-weight: bold;
                border-bottom: 5px solid #dcdfe1;
            }}
            footer {{
                background-color: #8e44ad;
                color: white;
                text-align: center;
                padding: 15px 0;
                position: fixed;
                width: 100%;
                bottom: 0;
            }}
            .content {{
                margin: 40px;
                padding: 30px;
                background-color: #ffffff;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
                border-radius: 10px;
                line-height: 1.6;
            }}
            pre {{
                white-space: pre-wrap;
                word-wrap: break-word;
                font-size: 16px;
                color: #34495e;
                background-color: #ecf0f1;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                margin-top: 20px;
            }}
            a {{
                color: #8e44ad;
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            .header-text {{
                color: #8e44ad;
                font-size: 20px;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <header>
            Stylish Converted HTML Page
        </header>
        <div class="content">
            <p class="header-text">Welcome to the Stylish HTML Version of Your Document</p>
            <pre>{content}</pre>
        </div>
        <footer>
            <p>Extracted By: Moni Uploader | Made By: Sanjay Kagra</p>
        </footer>
    </body>
    </html>
    """
    
    with open(output_html_path, 'w', encoding='utf-8') as html_file:
        html_file.write(html_content)

# Command handler for /t2hpage
@bot.on_message(filters.command("t2hpage"))
async def handle_t2hpage_command(client: Client, message: Message):
    await message.reply("✨ **Your HTML file is ready!** 🎉\n\n"
                        "We’ve successfully converted your document into a stylish **HTML page** with a beautiful design! 😍\n\n"
                        "You can download the HTML file below or **view it online**. 🌐\n\n"
                        "📥 **[Download HTML File](file://{output_html_path})**\n\n"
                        "👉 Or click below to view the content directly in your browser:\n"
                        "🌍 **[View Online HTML Page](http://yourserver.com/{os.path.basename(output_html_path)})**\n\n"
                        "Happy browsing! 📖✨\n\n"
                        "✅ **Made with love by Moni Uploader and Sanjay Kagra** 💖")

# Handler for receiving the .txt file
@bot.on_message(filters.document)
async def handle_txt_file(client: Client, message: Message):
    if message.document.mime_type == "text/plain":
        # Download the file to DOWNLOAD_DIR
        file_path = await message.download(DOWNLOAD_DIR)

        # Generate HTML file path (keeping the same name as the input .txt file)
        output_html_path = os.path.join(OUTPUT_DIR, os.path.basename(file_path).rsplit('.', 1)[0] + '.html')

        # Convert txt to html with styling
        txt_to_html(file_path, output_html_path)

        # Hosting the HTML file on a web server (Example URL - you need to replace it with your actual URL)
        hosted_url = f"http://yourserver.com/{os.path.basename(output_html_path)}"

        # Send the converted HTML file back to the user
        with open(output_html_path, 'rb') as html_file:
            await message.reply_document(html_file, caption="Here is your stylish HTML file!")

        # Send the URL link to the hosted HTML file
        await message.reply(f"You can view the file online by clicking the link below:\n{hosted_url}")

        # Clean up by deleting the downloaded files
        os.remove(file_path)
        os.remove(output_html_path)



#======= DATE ======


# Handle the /date command
@bot.on_message(filters.command("date"))
async def date_command(client, message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Premium check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"
            "Please subscribe to use this feature.\n\n"
            "Contact admin for subscription details."
        )
        return

    # Ask user to upload a .txt file with a friendly design
    await message.reply_text(
        "🔄 **Welcome!**\n\n"
        "Please upload a `.txt` file to process.\n\n"
        "Once uploaded, I will help you select the subjects you want to include in your file processing. 🌟",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Upload `.txt` file", callback_data="upload_txt")]
        ])
    )

# Handle the file upload and subject selection
@bot.on_message(filters.document)
async def handle_file_upload(client, message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Premium check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"
            "Please subscribe to use this feature.\n\n"
            "Contact admin for subscription details."
        )
        return

    file = message.document
    file_name = file.file_name
    file_path = await file.download()

    # Ask for subjects with an elegant design
    await message.reply_text(
        "🌟 **Great! Now, select the subjects you want to process:**\n\n"
        "You can either choose specific subjects or select **all** for processing.\n\n"
        "To select multiple subjects, just type their numbers separated by commas (e.g., `1, 2, 5`).\n\n"
        "Or simply type `all` to select all subjects.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Maths", callback_data="1"),
             InlineKeyboardButton("English", callback_data="2")],
            [InlineKeyboardButton("Geography", callback_data="3"),
             InlineKeyboardButton("Polity", callback_data="4")],
            [InlineKeyboardButton("Reasoning", callback_data="5"),
             InlineKeyboardButton("Chemistry", callback_data="6")],
            [InlineKeyboardButton("Physics", callback_data="7"),
             InlineKeyboardButton("Current Affairs", callback_data="8")],
            [InlineKeyboardButton("Static GK", callback_data="9"),
             InlineKeyboardButton("Select All", callback_data="all")]
        ])
    )

# Handle the subject selection
@bot.on_message(filters.text)
async def handle_subject_selection(client, message):
    if message.text.lower() == 'all':
        selected_subjects = ['1', '2', '3', '4', '5', '6', '7', '8', '9']
    else:
        selected_subjects = message.text.split(',')

    # Get the uploaded file
    file = message.document
    file_name = file.file_name
    file_path = await file.download()

    # Process the file here based on the selected subjects
    processed_file = process_file(file_path, selected_subjects)

    # Send the processed file back to the user
    await message.reply_document(
        document=processed_file,
        caption="✅ **Your processed file is ready!**\n\n"
                "Here is the file with your selected subjects. 🎉",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Download again", callback_data="download_again")]
        ])
    )

# Function to process the file based on selected subjects
def process_file(file_path, selected_subjects):
    # Simulate file processing (like filtering content based on selected subjects)
    processed_file_path = f"processed_{os.path.basename(file_path)}"

    with open(file_path, 'r') as file:
        lines = file.readlines()

    with open(processed_file_path, 'w') as processed_file:
        for line in lines:
            for subject in selected_subjects:
                if subject in line:
                    processed_file.write(line)

    return processed_file_path

#=========/jwt==========

# --- JWT Command Flow Store ---
jwt_request_messages = {}

# --- /jwt Command ---
@bot.on_message(filters.command("jwt"))
async def jwt_command_handler(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Premium check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"
            "Please subscribe to use this feature."
        )
        return

    sent = await message.reply("📝 **Send your token inside a `.txt` file** to decode it...")
    jwt_request_messages[user_id] = sent

# --- File Upload Handler ---
@bot.on_message(filters.document)
async def handle_token_file(client, message: Message):
    user_id = str(message.from_user.id)

    if user_id not in jwt_request_messages:
        return  # Ignore if user didn’t trigger /jwt

    doc = message.document

    # Validate .txt file
    if not doc.file_name.endswith(".txt") or doc.mime_type != "text/plain":
        await message.reply("❌ Please upload a valid `.txt` file containing your token.")
        return

    file_path = await message.download()
    with open(file_path, "r") as f:
        token = f.read().strip()

    try:
        # Decode JWT payload
        payload_part = token.split('.')[1]
        padding = len(payload_part) % 4
        if padding:
            payload_part += '=' * (4 - padding)
        decoded = base64.urlsafe_b64decode(payload_part)
        payload_data = json.loads(decoded)

        # --- Timestamp decode add here ---
        timestamp_fields = ['timestamp', 'exp']
        for field in timestamp_fields:
            if field in payload_data:
                try:
                    ts = int(payload_data[field])
                    utc_time = datetime.datetime.utcfromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
                    ist_time = (datetime.datetime.utcfromtimestamp(ts) + datetime.timedelta(hours=5, minutes=30)).strftime('%Y-%m-%d %H:%M:%S')
                    payload_data[f'{field}_utc'] = utc_time
                    payload_data[f'{field}_ist'] = ist_time
                except Exception as e:
                    pass
        # --- Timestamp decode done ---

    except Exception as e:
        await message.reply(f"❌ Failed to decode token:\n`{str(e)}`")
        return

    # Beautify Output
    info = "\n".join([f"**{k.capitalize()}**: `{v}`" for k, v in payload_data.items()])
    user_display = payload_data.get('id', 'unknown')

    await message.reply_text(
        f"✅ **Token Decoded Successfully!**\n\n"
        f"{info}\n\n"
        f"**Your Login**:\n`{token}:{user_display}@MadXABhi_Robot`\n",        
        disable_web_page_preview=True
    )

    # Cleanup
    jwt_request_messages.pop(user_id, None)
    os.remove(file_path)


#==========/html===========

# ✅ Directories
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ✅ Extract Title from Link
def extract_title_from_link(link):
    title = re.sub(r"https?://\S+/", "", link).replace("-", " ").replace("_", " ").split("/")[-1]
    return title.split(".")[0]  # Remove file extensions

# ✅ Parse TXT File
def parse_txt(file_path):
    subjects = {}
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            current_subject, current_topic = None, None
            for line in file:
                line = line.strip()
                if not line:
                    continue
                if ":" in line and "http" not in line:
                    parts = line.split(":", 1)
                    current_subject = parts[0].strip()
                    current_topic = parts[1].strip()
                    subjects.setdefault(current_subject, {})[current_topic] = []
                elif "http" in line and current_subject and current_topic:
                    title = extract_title_from_link(line)
                    subjects[current_subject][current_topic].append((line, title))
    except Exception as e:
        print(f"Error processing TXT file: {e}")
    return subjects

# ✅ Generate Colorful HTML
def generate_html(file_name, subjects):
    html_file_path = os.path.join(OUTPUT_DIR, f"{file_name}.html")
    try:
        with open(html_file_path, "w", encoding="utf-8") as file:
            file.write(f"""
            <html>
            <head>
                <title>{html.escape(file_name)}</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        background: linear-gradient(to bottom, #ffccff, #ccffff);
                        color: #333;
                        max-width: 900px;
                        margin: auto;
                        padding: 20px;
                        border-radius: 10px;
                        box-shadow: 0px 0px 15px rgba(0, 0, 0, 0.3);
                    }}
                    h1 {{
                        background: linear-gradient(to right, #ff5733, #ffcc00);
                        color: white;
                        padding: 15px;
                        border-radius: 10px;
                        text-align: center;
                    }}
                    h2 {{
                        background: linear-gradient(to right, #33ccff, #ff66ff);
                        color: white;
                        padding: 10px;
                        border-radius: 8px;
                    }}
                    h3 {{
                        background: linear-gradient(to right, #ff9966, #ff5e62);
                        color: white;
                        padding: 8px;
                        border-radius: 6px;
                        text-align: center;
                    }}
                    ul {{
                        list-style-type: none;
                        padding: 0;
                    }}
                    li {{
                        padding: 12px;
                        background: linear-gradient(to right, #ff9966, #ff5e62);
                        margin: 8px 0;
                        border-radius: 8px;
                        transition: 0.3s;
                        font-size: 16px;
                        text-align: center;
                    }}
                    li:hover {{
                        background: linear-gradient(to right, #ffcc00, #ff3300);
                        color: white;
                    }}
                    a {{
                        text-decoration: none;
                        color: white;
                        font-weight: bold;
                        display: block;
                    }}
                    a:hover {{
                        color: yellow;
                    }}
                    .footer {{
                        text-align: center;
                        margin-top: 30px;
                        padding: 15px;
                        background: linear-gradient(to right, #0099cc, #33cc33);
                        color: white;
                        border-radius: 10px;
                        font-size: 18px;
                    }}
                </style>
            </head>
            <body>
                <h1>🚀 Generated By Moni Uploader 1</h1>
                <h3>📌 Table of Contents</h3>
                <ul>
            """)

            for subject_name in subjects:
                file.write(f'<li><a href="#{html.escape(subject_name)}">📘 {html.escape(subject_name)}</a></li>')

            file.write("</ul>")

            for subject_name, topics in subjects.items():
                file.write(f'<h2 id="{html.escape(subject_name)}">📖 {html.escape(subject_name)}</h2>')
                for topic_name, links in topics.items():
                    file.write(f'<h3>📌 {html.escape(topic_name)}</h3><ul>')
                    for link, title in links:
                        file_type = "📄 PDF" if ".pdf" in link else "▶ Video"
                        file.write(f'<li><a href="{html.escape(link)}">{file_type}: {html.escape(title)}</a></li>')
                    file.write("</ul>")

            file.write("<div class='footer'>💖 Extracted By Moni🩷</div></body></html>")
    except Exception as e:
        print(f"Error writing HTML file: {e}")
    return html_file_path

# ✅ Handle TXT to HTML Conversion
@bot.on_message(filters.command("t2h"))
async def txt_to_html_command(client: bot, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"           
        )
        return

    if not message.reply_to_message or not message.reply_to_message.document:
        await message.reply_text("📂 **Please reply to a TXT file!**")
        return

    file_name = message.reply_to_message.document.file_name
    if not file_name.endswith(".txt"):
        await message.reply_text("❌ **Only TXT files are supported!**")
        return

    file_path = os.path.join(UPLOAD_DIR, file_name)
    output_file_path = os.path.join(OUTPUT_DIR, f"{file_name}.html")

    # ✅ Step 1: Downloading File
    status = await message.reply_text("📥 **Downloading TXT file...**")
    try:
        await bot.download_media(message.reply_to_message, file_path)
    except Exception as e:
        await status.edit_text(f"❌ **Download Failed:** {e}")
        return

    await status.edit_text("✅ **TXT uploaded successfully!**")

    # ✅ Step 2: Processing TXT File
    await status.edit_text("⏳ **Processing TXT to HTML...**")
    subjects = parse_txt(file_path)
    html_file = generate_html(file_name, subjects)

    if not os.path.exists(html_file):
        await status.edit_text("❌ **Failed to generate HTML file!**")
        return

    await status.edit_text("✅ **HTML successfully converted!**")

    # ✅ Step 3: Sending HTML File
    await status.edit_text("📤 **Sending HTML file to you...**")
    try:
        await message.reply_document(html_file, caption="🎉 **Here is your HTML file by Moni🩷**")
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ **Error sending file:** {e}")


#=============/h2t==============


@bot.on_message(filters.command('h2t'))
async def add_channel(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"           
        )
        return

    # Inform the user to send the HTML file and its name
    await message.reply_text(
        "🎉 **Welcome to the HTML to Text Converter!**\n\n"
        "Please send your **HTML file** along with your desired **file name**! 📁\n\n"
        "For example: **'myfile.html'**\n"
        "Once you send the file, we'll process it and provide a neatly formatted text file for you! ✨"
    )

    try:
        # Wait for user to send HTML file
        input_message: Message = await bot.listen(message.chat.id)
        if not input_message.document:
            await message.reply_text(
                "🚨 **Error**: You need to send a valid **HTML file**. Please send a file with the `.html` extension."
            )
            return

        html_file_path = await input_message.download()

        # Ask the user for a custom file name
        await message.reply_text(
            "🔤 **Now, please provide the file name (without extension)**\n\n"
            "For example: **'output'** or **'video_list'**\n\n"
            "If you're unsure, we'll default to 'output'."
        )

        # Wait for the custom file name input
        file_name_input: Message = await bot.listen(message.chat.id)
        custom_file_name = file_name_input.text.strip()

        # If the user didn't provide a name, use the default one
        if not custom_file_name:
            custom_file_name = "output"

        await file_name_input.delete(True)

        # Process the HTML file and extract data
        with open(html_file_path, 'r') as f:
            soup = BeautifulSoup(f, 'html.parser')
            tables = soup.find_all('table')
            if not tables:
                await message.reply_text(
                    "🚨 **Error**: No tables found in the HTML file. Please ensure the HTML file contains valid data."
                )
                return

            videos = []
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all('td')
                    if len(cols) >= 2:  # Ensure there's both a name and link
                        name = cols[0].get_text().strip()
                        link = cols[1].find('a')['href']
                        videos.append(f'{name}: {link}')

        # Create and send the .txt file with the custom name
        txt_file = os.path.splitext(html_file_path)[0] + f'_{custom_file_name}.txt'
        with open(txt_file, 'w') as f:
            f.write('\n'.join(videos))

        # Send the generated text file to the user with a pretty caption
        await message.reply_document(
            document=txt_file,
            caption=f"🎉 **Here is your neatly formatted text file**: `{custom_file_name}.txt`\n\n"
                    "You can now download and use the extracted content! 📥"
        )

        # Remove the temporary text file after sending
        os.remove(txt_file)

    except Exception as e:
        # In case of any error, send a generic error message
        await message.reply_text(
            f"🚨 **An unexpected error occurred**: {str(e)}.\nPlease try again or contact support if the issue persists."
        )



#==========Webscrape============


# 📌 Subscription Check
def read_subscription_data():
    return [("123456789", "Premium")]  # Replace with actual user data

# 🔍 Scraping using Playwright (Fastest)
async def scrape_with_playwright(url):
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, executable_path="/usr/bin/chromium")
            page = await browser.new_page()
            await page.goto(url)
            html = await page.content()
            await browser.close()

            soup = BeautifulSoup(html, "html.parser")
            links = [(a.text.strip(), a["href"]) for a in soup.find_all("a", href=True)]
            return links
    except Exception as e:
        return f"❌ Playwright Error: {e}"

# 🕵 Scraping using Selenium (Backup if Playwright Fails)
async def scrape_with_selenium(url):
    try:
        options = webdriver.ChromeOptions()
        options.binary_location = "/usr/bin/google-chrome-stable"  # Linux
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        driver = uc.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        driver.get(url)
        await asyncio.sleep(5)  # ⏳ Wait for page load

        soup = BeautifulSoup(driver.page_source, "html.parser")
        driver.quit()

        links = [(a.text.strip(), a["href"]) for a in soup.find_all("a", href=True)]
        return links
    except Exception as e:
        return f"❌ Selenium Error: {e}"

# 🤖 Telegram Bot Command
@bot.on_message(filters.command('webscrape'))
async def webscrape(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # 🚫 Premium Check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text("🚫 **Access Denied!**\n\n💎 This feature is only for **Premium Users**.")
        return

    # 🔹 Step 1: Ask for URL
    await message.reply_text("🔗 **Send the website URL you want to scrape:**")

    url_message = await client.listen(message.chat.id)
    url = url_message.text

    # ⏳ Step 2: Start Scraping
    await message.reply_text("🔍 **Scraping in progress...**\n\n📌 **Method: Playwright** ⚡")

    links = await scrape_with_playwright(url)
    
    if isinstance(links, str):  # If Playwright fails, switch to Selenium
        await message.reply_text(f"\n⚠ **Playwright failed! Switching to Selenium...** 🕵")
        links = await scrape_with_selenium(url)

    if isinstance(links, str):  # If both fail
        await message.reply_text(f"\n❌ **Scraping failed!**\n\n💡 **Error:** {links}")
    else:
        # 📂 Step 3: Ask for Filename
        await message.reply_text("📁 **Send a filename (without extension) to save the links:**")

        filename_message = await client.listen(message.chat.id)
        filename = filename_message.text + ".txt"

        with open(filename, "w", encoding="utf-8") as file:
            for title, link in links:
                file.write(f"{title} - {link}\n")

        # 📥 Step 4: Send File to User
        await message.reply_document(filename)
        os.remove(filename)
        await message.reply_text("✅ **Scraping Complete!** 📜 Check your file for all extracted links.")



#==========J2T========


# Define download directory
download_dir = 'downloads/json'
if not os.path.exists(download_dir):
    os.makedirs(download_dir)

def read_subscription_data():
    """ Read subscription data from a file. """
    try:
        with open("subscriptions.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

@bot.on_message(filters.command('j2t'))
async def json_to_txt(client, message: Message):
    """ Converts JSON file to TXT in Title (Subname): Video Link format """

    # ✅ Premium User Check
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"
            "🔑 Please contact the admin for subscription details."
        )
        return

    await message.reply_text("📂 **Send a JSON file to convert it into a TXT file.**")

    try:
        response = await bot.listen(message.chat.id, timeout=60)
    except asyncio.TimeoutError:
        await message.reply_text("⏳ **Timeout! You didn’t send a JSON file. Try again.**")
        return

    # ✅ Validate JSON file
    if not response.document or not response.document.file_name.endswith(".json"):
        await message.reply_text("🚫 **Please send a valid JSON file.**")
        return

    status_message = await response.reply_text("📥 **JSON file received... Downloading...**")

    # ✅ Secure filename
    json_filename = response.document.file_name
    safe_json_filename = re.sub(r'[^\w\s-]', '_', json_filename)  
    file_path = os.path.join(download_dir, safe_json_filename)

    try:
        # ✅ Download JSON file
        downloaded_path = await bot.download_media(response.document.file_id, file_name=file_path)

        if not os.path.exists(downloaded_path):
            await status_message.edit("❌ **Download failed. Please try again.**")
            return

        await status_message.edit("📖 **Reading JSON file...**")

        # ✅ Read and validate JSON
        try:
            with open(downloaded_path, 'r', encoding="utf-8") as json_file:
                json_data = json.load(json_file)
        except json.JSONDecodeError:
            await status_message.edit("❌ **Invalid JSON file.**")
            os.remove(downloaded_path)
            return

        # ✅ Ask for output filename
        await status_message.edit("📛 **Send a name for the TXT file (or type 'd' for default name):**")

        try:
            user_response = await bot.listen(message.chat.id, timeout=30)
        except asyncio.TimeoutError:
            await status_message.edit("⏳ **Timeout! Using default name.**")
            user_response = "d"

        # ✅ Determine output file name
        user_input = user_response.text.strip()

        if user_input.lower() == "d":
            output_filename = os.path.splitext(safe_json_filename)[0] + ".txt"
        else:
            output_filename = re.sub(r'[^\w\s-]', '_', user_input) + ".txt"

        output_file_path = os.path.join(download_dir, output_filename)

        # ✅ Write JSON to TXT (Title (Subname): Video Link format)
        with open(output_file_path, 'w', encoding="utf-8") as txt_file:
            for entry in json_data:
                title = entry.get("title", "Unknown Title")
                subname = entry.get("subname", "").strip()
                file_url = entry.get("file_url", "No URL")

                # Format: Title (Subname): Video Link
                if subname:
                    txt_file.write(f"{title} ({subname}): {file_url}\n")
                else:
                    txt_file.write(f"{title}: {file_url}\n")

        await status_message.edit("📤 **TXT file ready. Sending...**")

        # ✅ Send TXT file
        await bot.send_document(message.chat.id, output_file_path)

        # ✅ Cleanup
        os.remove(downloaded_path)
        os.remove(output_file_path)

        await status_message.edit("✅ **TXT file sent successfully!**")

    except Exception as e:
        await status_message.edit(f"❌ **Error:** {str(e)}")
        
    


#============t2t==========


@bot.on_message(filters.command('t2t'))
async def text_to_txt(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if the user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"           
        )
        return

    # Inform the user to send the text data and its desired file name
    await message.reply_text(
        "🎉 **Welcome to the Text to .txt Converter!**\n\n"
        "Please send the **text** you want to convert into a `.txt` file.\n\n"
        "Afterward, provide the **file name** you prefer for the .txt file (without extension)."
    )

    try:
        # Wait for the user to send the text data
        input_message: Message = await bot.listen(message.chat.id)

        # Ensure the message contains text
        if not input_message.text:
            await message.reply_text(
                "🚨 **Error**: Please send valid text data to convert into a `.txt` file."
            )
            return

        text_data = input_message.text.strip()

        # Ask the user for the custom file name
        await message.reply_text(
            "🔤 **Now, please provide the file name (without extension)**\n\n"
            "For example: **'output'** or **'document'**\n\n"
            "If you're unsure, we'll default to 'output'."
        )

        # Wait for the custom file name input
        file_name_input: Message = await bot.listen(message.chat.id)
        custom_file_name = file_name_input.text.strip()

        # If the user didn't provide a name, use the default one
        if not custom_file_name:
            custom_file_name = "output"

        await file_name_input.delete(True)

        # Create and save the .txt file with the custom name
        txt_file = os.path.join("downloads", f'{custom_file_name}.txt')
        os.makedirs(os.path.dirname(txt_file), exist_ok=True)  # Ensure the directory exists
        with open(txt_file, 'w') as f:
            f.write(text_data)

        # Send the generated text file to the user with a pretty caption
        await message.reply_document(
            document=txt_file,
            caption=f"🎉 **Here is your text file**: `{custom_file_name}.txt`\n\n"
                    "You can now download your content! 📥"
        )

        # Remove the temporary text file after sending
        os.remove(txt_file)

    except Exception as e:
        # In case of any error, send a generic error message
        await message.reply_text(
            f"🚨 **An unexpected error occurred**: {str(e)}.\nPlease try again or contact support if the issue persists."
        )



#=============/E2t===============



# Define paths for uploaded file and processed file
UPLOAD_FOLDER = '/path/to/upload/folder'
EDITED_FILE_PATH = '/path/to/save/edited_output.txt'

@bot.on_message(filters.command('e2t'))
async def edit_txt(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if the user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"            
        )
        return

    # Prompt the user to upload the .txt file
    await message.reply_text(
        "🎉 **Welcome to the .txt File Editor!**\n\n"
        "Please send your `.txt` file containing subjects, links, and topics."
    )

    # Wait for the user to upload the file
    input_message: Message = await bot.listen(message.chat.id)
    if not input_message.document:
        await message.reply_text("🚨 **Error**: Please upload a valid `.txt` file.")
        return

    # Get the file name
    file_name = input_message.document.file_name.lower()

    # Define the path where the file will be saved
    uploaded_file_path = os.path.join(UPLOAD_FOLDER, file_name)

    # Download the file
    uploaded_file = await input_message.download(uploaded_file_path)

    # After uploading the file, prompt the user for the file name or 'd' for default
    await message.reply_text(
        "🔄 **Send your .txt file name, or type 'd' for the default file name.**"
    )

    # Wait for the user's response
    user_response: Message = await bot.listen(message.chat.id)
    if user_response.text:
        user_response_text = user_response.text.strip().lower()
        if user_response_text == 'd':
            # Handle default file name logic (e.g., use the original file name)
            final_file_name = file_name
        else:
            final_file_name = user_response_text + '.txt'
    else:
        final_file_name = file_name  # Default to the uploaded file name

    # Read and process the uploaded file
    try:
        with open(uploaded_file, 'r', encoding='utf-8') as f:
            content = f.readlines()
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to read the file.\n\nDetails: {e}")
        return

    # Parse the content into subjects with links and topics
    subjects = {}
    current_subject = None
    for line in content:
        line = line.strip()
        if line and ":" in line:
            # Split the line by the first ":" to separate title and URL
            title, url = line.split(":", 1)
            title, url = title.strip(), url.strip()

            # Add the title and URL to the dictionary
            if title in subjects:
                subjects[title]["links"].append(url)
            else:
                subjects[title] = {"links": [url], "topics": []}

            # Set the current subject
            current_subject = title
        elif line.startswith("-") and current_subject:
            # Add topics under the current subject
            subjects[current_subject]["topics"].append(line.strip("- ").strip())

    # Sort the subjects alphabetically and topics within each subject
    sorted_subjects = sorted(subjects.items())
    for title, data in sorted_subjects:
        data["topics"].sort()

    # Save the edited file to the defined path with the final file name
    try:
        final_file_path = os.path.join(UPLOAD_FOLDER, final_file_name)
        with open(final_file_path, 'w', encoding='utf-8') as f:
            for title, data in sorted_subjects:
                # Write title and its links
                for link in data["links"]:
                    f.write(f"{title}:{link}\n")
                # Write topics under the title
                for topic in data["topics"]:
                    f.write(f"- {topic}\n")
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to write the edited file.\n\nDetails: {e}")
        return

    # Send the sorted and edited file back to the user
    try:
        await message.reply_document(
            document=final_file_path,
            caption="🎉 **Here is your edited .txt file with subjects, links, and topics sorted alphabetically!**"
        )
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to send the file.\n\nDetails: {e}")
    finally:
        # Clean up the temporary file
        if os.path.exists(uploaded_file_path):
            os.remove(uploaded_file_path)



#================/Playlist-Function===========



# --- Configuration ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# --- Utility Functions ---

def read_subscription_data():
    """
    Reads subscription data from a JSON file to verify premium users.
    """
    try:
        with open("subscription_data.json", "r") as file:
            return json.load(file)  # Expected format: [["user_id", "expiry_date"], ...]
    except FileNotFoundError:
        return []

def sanitize_filename(name):
    """
    Sanitizes a string to create a valid filename.
    """
    return re.sub(r'[^\w\s-]', '', name).strip().replace(' ', '_')

def get_videos_with_ytdlp(url):
    """
    Retrieves video titles and URLs using `yt-dlp`.
    If a title is not available, only the URL is saved.
    """
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'skip_download': True,
    }
    try:
        with YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(url, download=False)
            if 'entries' in result:
                title = result.get('title', 'Unknown Title')
                videos = {}
                for entry in result['entries']:
                    video_url = entry.get('url', None)
                    video_title = entry.get('title', None)
                    if video_url:
                        videos[video_title if video_title else "Unknown Title"] = video_url
                return title, videos
            return None, None
    except Exception as e:
        logging.error(f"Error retrieving videos: {e}")
        return None, None

def save_to_file(videos, name):
    """
    Saves video titles and URLs to a .txt file.
    If a title is unavailable, only the URL is saved.
    """
    filename = f"{sanitize_filename(name)}.txt"
    with open(filename, 'w', encoding='utf-8') as file:
        for title, url in videos.items():
            if title == "Unknown Title":
                file.write(f"{url}\n")
            else:
                file.write(f"{title}: {url}\n")
    return filename


#===============/Yt2txt================


@bot.on_message(filters.command('yt2txt'))
async def ytplaylist_to_txt(client: Client, message: Message):
    """
    Handles the extraction of YouTube playlist/channel videos and sends a .txt file.
    """
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Verify premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 **You are not a premium user.**\n\n"           
        )
        return

    # Request YouTube URL
    await message.delete()
    editable = await message.reply_text("📥 **Please enter the YouTube Playlist or Channel URL:**")
    input_msg = await client.listen(editable.chat.id)
    youtube_url = input_msg.text
    await input_msg.delete()
    await editable.delete()

    # Process the URL
    title, videos = get_videos_with_ytdlp(youtube_url)
    if videos:
        file_name = save_to_file(videos, title)
        await message.reply_document(
            document=file_name, 
            caption=f"🎉 **Here is the text file with titles and URLs:** `{title}`"
        )
        os.remove(file_name)
    else:
        await message.reply_text("⚠️ **Unable to retrieve videos. Please check the URL.**")



#=======================Fake-Cookies-Yt=============


# Admin user ID (change to your actual Telegram ID)
ADMIN_ID = 5548106944  # Replace this with your admin ID

# Function to generate a random string of letters and digits
def random_string(length=10):
    """Generate a random string of fixed length."""
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(length))

# Function to generate a fake cookies.txt file
def generate_fake_cookies(file_name='cookies.txt', num_cookies=5):
    """Generate a fake cookies.txt file with random data."""
    with open(file_name, 'w') as f:
        # Write the cookie file header
        f.write("# HTTP Cookie File\n")
        
        # Generate fake cookies
        for _ in range(num_cookies):
            domain = ".youtube.com"  # Target domain (can be customized)
            flag = "TRUE"
            path = "/"
            secure = "FALSE"
            expiration = "2147483647"  # Far future date (Unix timestamp)
            name = random_string(random.randint(5, 10))  # Random cookie name
            value = random_string(random.randint(10, 20))  # Random cookie value
            
            # Write the cookie line to the file
            f.write(f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n")

# Function to send a confirmation message to the user
async def send_confirmation_message(chat_id, message):
    """Send a confirmation message to the user."""
    await app.send_message(chat_id, message)


#=============/fake_cookie=========


# Handler for the /fake_cookie command
@bot.on_message(filters.command("fake_cookie") & filters.private)
async def fake_cookie_handler(client: Client, m: Message):
    """
    Command: /fake_cookie
    Allows the admin to generate and send a fake cookies file.
    """
    # Ensure the user is the admin
    if m.from_user.id != ADMIN_ID:
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    # Generate the fake cookies file
    generate_fake_cookies()

    # Send the cookies file to the user
    try:
        await client.send_document(m.chat.id, "cookies.txt")
    except Exception as e:
        await m.reply_text(f"❌ An error occurred while sending the file: {e}")
        return

    # Send a success confirmation message
    await send_confirmation_message(m.chat.id, "✅ Fake cookies file has been generated and sent.")

    # Optionally, delete the file after sending
    try:
        os.remove("cookies.txt")
    except FileNotFoundError:
        pass  # Ignore if the file is already deleted


#============txt master =============


# Function to sanitize file names (remove spaces and special characters)
def sanitize_filename(filename):
    # Replace spaces with underscores and remove non-Latin characters
    sanitized_name = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', filename)  # Replace any non-Latin character with an underscore
    return sanitized_name

# Function to read subscription data
def read_subscription_data(file_name='subscription_data.txt'):
    """Read subscription data from the file and return it as a list of tuples."""
    subscription_data = []
    try:
        with open(file_name, 'r') as f:
            for line in f:
                user_id, expiration_date = line.strip().split()
                subscription_data.append((user_id, expiration_date))
    except FileNotFoundError:
        # If the file doesn't exist, return an empty list
        return []
    return subscription_data

# Function to find the differences between two text files
def find_differences(file1, file2):
    """Compare two .txt files and return the lines that are in the first file but not the second."""
    if not os.path.exists(file1):
        raise FileNotFoundError(f"{file1} not found.")
    if not os.path.exists(file2):
        raise FileNotFoundError(f"{file2} not found.")
    
    with open(file1, 'r') as f1:
        file1_lines = f1.readlines()
    
    with open(file2, 'r') as f2:
        file2_lines = f2.readlines()
    
    # Finding the difference (lines in file1 not in file2)
    diff = [line for line in file1_lines if line not in file2_lines]
    
    return diff

# Function to create a new file with the differing links and titles
def create_diff_file(diff, output_filename="Moni_diff.txt"):
    """Create a new file with the differing links."""
    with open(output_filename, 'w') as f:
        for line in diff:
            f.write(line)


# Create a directory for file downloads
DOWNLOAD_DIR = 'downloads/'
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)  # Create the downloads directory if it doesn't exist



#==================/Tcut==============


# Handler for the /tcut command
@bot.on_message(filters.command("tcut"))
async def tcut_handler(client: Client, m: Message):
    """
    Command: /tcut
    Allows the user to upload two .txt files, compares them, and generates a new file with the differences.
    """
    user_id = str(m.from_user.id)
    
    # Send initial message asking for subscription
    subscription_msg = await m.reply_text("Checking subscription... Please wait.")
    
    # Check subscription status
    subscription_data = read_subscription_data()
    
    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await subscription_msg.edit_text(
            "🚫 **You are not a premium user.**\n\n"            
        )
        return

    # Ask for the first .txt file
    await subscription_msg.edit_text("📂 Please send the first .txt file.")
    
    # Wait for the first .txt file
    first_file_message = await bot.listen(m.chat.id, filters.document)

    if not first_file_message.document.file_name.endswith('.txt'):
        await subscription_msg.edit_text("❌ Please send a valid .txt file.")
        return
    
    # Sanitize the file name to avoid special characters
    first_file_path = os.path.join(DOWNLOAD_DIR, sanitize_filename(f"first_file_{m.from_user.id}.txt"))
    
    # Send a message about downloading the file
    await subscription_msg.edit_text(f"Downloading first file: {first_file_path}")
    
    # Download the file
    await first_file_message.download(first_file_path)
    
    # Check if the file exists after downloading
    if not os.path.exists(first_file_path):
        await subscription_msg.edit_text(f"❌ The first file {first_file_path} was not downloaded correctly.")
        return

    # Confirmation of successful download
    await subscription_msg.edit_text(f"First file downloaded successfully: {first_file_path}")
    
    # Delete the first file message after download
    await first_file_message.delete()

    # Ask for the second .txt file
    await subscription_msg.edit_text("📂 Please send the second .txt file.")
    
    # Wait for the second .txt file
    second_file_message = await bot.listen(m.chat.id, filters.document)

    if not second_file_message.document.file_name.endswith('.txt'):
        await subscription_msg.edit_text("❌ Please send a valid .txt file.")
        return
    
    # Sanitize the file name to avoid special characters
    second_file_path = os.path.join(DOWNLOAD_DIR, sanitize_filename(f"second_file_{m.from_user.id}.txt"))
    
    # Send a message about downloading the file
    await subscription_msg.edit_text(f"Downloading second file: {second_file_path}")
    
    # Download the file
    await second_file_message.download(second_file_path)
    
    # Check if the second file exists after downloading
    if not os.path.exists(second_file_path):
        await subscription_msg.edit_text(f"❌ The second file {second_file_path} was not downloaded correctly.")
        return

    # Confirmation of successful download
    await subscription_msg.edit_text(f"Second file downloaded successfully: {second_file_path}")
    
    # Delete the second file message after download
    await second_file_message.delete()

    # Find differences between the two files
    try:
        diff = find_differences(first_file_path, second_file_path)
    except FileNotFoundError as e:
        await subscription_msg.edit_text(str(e))
        return

    # If no differences found
    if not diff:
        await subscription_msg.edit_text("✅ No differences found between the two files.")
        os.remove(first_file_path)
        os.remove(second_file_path)
        return

    # Create the new file with differences
    output_filename = os.path.join(DOWNLOAD_DIR, "Moni_diff.txt")
    create_diff_file(diff, output_filename)

    # Send the generated file to the user
    await subscription_msg.edit_text("✅ Differences found! Sending the generated file...")

    await client.send_document(m.chat.id, output_filename)

    # Clean up the files
    os.remove(first_file_path)
    os.remove(second_file_path)
    os.remove(output_filename)

    # Final confirmation message
    await subscription_msg.edit_text("✅ The file with the differing links has been sent.")


#==========Notes===========

import shutil
import ffmpeg
import speech_recognition as sr
import cv2
from fpdf import FPDF
from pyrogram import Client, filters


# 🔹 Subscription Data Reading
def read_subscription_data():
    try:
        with open("subscription_data.txt", "r") as file:
            return [line.strip().split() for line in file.readlines()]
    except FileNotFoundError:
        return []

# 🔹 Check Subscription Status
def check_subscription(user_id):
    subscription_data = read_subscription_data()
    return any(user[0] == user_id for user in subscription_data)

# 🔹 Extract Audio from Video Using ffmpeg
def extract_audio(video_path):
    try:
        audio_path = "audio.wav"
        ffmpeg.input(video_path).output(audio_path).run(overwrite_output=True)
        return audio_path
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return None

# 🔹 Convert Audio to Text (Smart Notes)
def audio_to_text(audio_path):
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data, language="hi-IN")  # Supports Hindi & English
    except Exception as e:
        print(f"Error converting audio to text: {e}")
        return None

# 🔹 Extract Frames from Video Using OpenCV
def extract_frames(video_path):
    try:
        frames_folder = "frames"
        os.makedirs(frames_folder, exist_ok=True)

        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_interval = max(1, total_frames // 10)  # Take only key frames

        frame_count = 0
        extracted = 0
        while True:
            success, frame = cap.read()
            if not success:
                break
            if frame_count % frame_interval == 0:
                cv2.imwrite(os.path.join(frames_folder, f"frame_{extracted}.jpg"), frame)
                extracted += 1
            frame_count += 1
        cap.release()
        return frames_folder
    except Exception as e:
        print(f"Error extracting frames: {e}")
        return None

# 🔹 Create a Beautiful PDF from Text
def save_text_as_pdf(text, pdf_path):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", style='', size=12)
        pdf.multi_cell(0, 10, text, border=0, align="L")
        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error saving PDF: {e}")
        return False

# 🔹 Create a PDF from Frames
def frames_to_pdf(frames_folder, pdf_path):
    try:
        pdf = FPDF()
        for img in sorted(os.listdir(frames_folder)):
            pdf.add_page()
            pdf.image(os.path.join(frames_folder, img), x=10, y=10, w=180)
        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error creating frames PDF: {e}")
        return False

# 🔹 Create a Combined PDF (Text + Frames)
def create_combined_pdf(text, frames_folder, pdf_path):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", style='', size=12)
        pdf.multi_cell(0, 10, f"📖 Audio Notes:\n\n{text}\n\n", border=0, align="L")

        for img in sorted(os.listdir(frames_folder)):
            pdf.add_page()
            pdf.image(os.path.join(frames_folder, img), x=10, y=10, w=180)

        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error creating combined PDF: {e}")
        return False


#===============/Notes==============


# 🔹 Bot Command: Video to Smart Audio Notes
@bot.on_message(filters.command("audio_notes"))
async def process_audio_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "🚫 Access Denied!\n\n"
            "🔑 Oops! It seems you're not a premium user. To unlock this feature, please contact the admin.\n\n"
            "✨ Upgrade Now for premium benefits!"
        )
        return

    msg = await message.reply("📥 Upload your video for Smart Audio Notes conversion. I'm ready to process it...🎬")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nProcessing your Audio Notes...🎧 Please wait...")

        # Process video
        audio_path = extract_audio(video_path)
        if not audio_path:
            await msg.edit("❌ Failed to extract audio. Please try again.")
            return

        text = audio_to_text(audio_path)
        if not text:
            await msg.edit("❌ Failed to convert audio to text. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "audio_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"
        if not save_text_as_pdf(text, pdf_path):
            await msg.edit("❌ Failed to create PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nI'm preparing your Audio Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Audio Notes!\n\n🔍 A detailed breakdown of the audio is now available.")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Audio Notes are ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)




#================Notes2================


# 🔹 Bot Command: Video to Smart Frames Notes
@bot.on_message(filters.command("frames_notes"))
async def process_frames_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "🚫 Oops! Access Restricted.\n\n"
            "🔑 You're not a premium user yet! To get exclusive access to Frames Notes, contact the admin.\n\n"
            "✨ Become a Premium Member Now for instant access!"
        )
        return

    msg = await message.reply("📥 Please upload your video to extract key frames for Smart Frames Notes...")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nExtracting key frames... 📸 Please wait...")

        # Process video
        frames_folder = extract_frames(video_path)
        if not frames_folder:
            await msg.edit("❌ Failed to extract frames. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "frames_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"
        if not frames_to_pdf(frames_folder, pdf_path):
            await msg.edit("❌ Failed to create PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nPreparing your Frames Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Frames Notes!\n\n📸 Key moments from your video are now captured in a PDF!")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Frames Notes are now ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(frames_folder):
            shutil.rmtree(frames_folder)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)




#==============Notes3===============



# 🔹 Bot Command: Video to Smart Combined Notes
@bot.on_message(filters.command("combined_notes"))
async def process_combined_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "🚫 Access Denied!\n\n"
            "🔑 Sorry! You need a premium subscription to unlock this feature. Please contact the admin.\n\n"
            "✨ Get Premium for combined video notes in both audio and frame format!"
        )
        return

    msg = await message.reply("📥 Upload your video for Smart Combined Notes (Audio + Frames). I’m working on making your notes awesome... 🎥🎧")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nExtracting audio and frames... Please wait...")

        # Process video (audio extraction)
        audio_path = extract_audio(video_path)
        if not audio_path:
            await msg.edit("❌ Failed to extract audio. Please try again.")
            return

        text = audio_to_text(audio_path)
        if not text:
            await msg.edit("❌ Failed to convert audio to text. Please try again.")
            return

        # Process video (frame extraction)
        frames_folder = extract_frames(video_path)
        if not frames_folder:
            await msg.edit("❌ Failed to extract frames. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "combined_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"

        # Create combined PDF (audio + frames)
        if not create_combined_pdf(text, frames_folder, pdf_path):
            await msg.edit("❌ Failed to create combined PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nI'm preparing your Combined Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Combined Notes!\n\n📸 Audio & Frame-based notes are now combined in a single PDF!")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Combined Notes are ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        if os.path.exists(frames_folder):
            shutil.rmtree(frames_folder)



#========wr2t==========


# Define directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

def read_subscription_data():
    file_path = "premium_users.txt"
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return [line.strip().split(",") for line in f.readlines()]
    return []

def modify_text(file_path, replacements, insertions, additions):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        for old, new in replacements.items():
            content = content.replace(old, new)

        for word, insert in insertions.items():
            content = content.replace(word, f"{word} {insert}")

        if additions:
            content += "\n" + "\n".join(additions)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as e:
        return str(e)
    return None

@bot.on_message(filters.command("wr2t"))
async def process_txt(client, message: Message):
    user_id = str(message.from_user.id)
    if not any(user[0] == user_id for user in read_subscription_data()):
        await message.reply_text(
            "🚫 Access Denied!\n\n"
            "🔒 This feature is for premium users only.\n"
            "💡 Upgrade to premium to unlock this command!"
        )
        return

    await message.reply_text(
        "📂 Upload Your TXT File\n\n"
        "🔹 Please send a .txt file that you want to modify."
    )

@bot.on_message(filters.document & filters.private)
async def receive_file(client, message: Message):
    if not message.document.file_name.endswith(".txt"):
        await message.reply_text("❌ Invalid File Format!\n\n⚠️ Please send a valid .txt file.")
        return

    file = message.document
    file_name = file.file_name
    file_path = os.path.join(DOWNLOAD_DIR, file_name)

    await client.download_media(file, file_path)
    await message.reply_text(f"✅ File Uploaded Successfully!\n📄 Filename: {file_name}\n🛠 Send modifications!")

    instruction = """📝 Modify Your Text File\n\n
🔄 Replace a word:  
old=new → Replaces old with new  
➕ Insert a word after another word:  
word+new_word → Adds new_word after word  
📌 Add a new sentence at the end:  
+This is a new sentence."""

    await message.reply_text(instruction)
    mod_response = await bot.listen(message.chat.id, timeout=90)

    if not mod_response.text:
        await message.reply_text("⏳ No modifications received.\n❌ Cancelling process.")
        return

    replacements, insertions, additions = {}, {}, []
    for line in mod_response.text.split("\n"):
        if "=" in line:
            old, new = line.split("=", 1)
            replacements[old.strip()] = new.strip()
        elif "+" in line and not line.startswith("+"):
            word, insert = line.split("+", 1)
            insertions[word.strip()] = insert.strip()
        elif line.startswith("+"):
            additions.append(line[1:].strip())

    if not (replacements or insertions or additions):
        await message.reply_text("⚠️ No valid modifications provided. Cancelling process.")
        return

    modified_file_path = os.path.join(UPLOAD_DIR, file_name)
    error = modify_text(file_path, replacements, insertions, additions)

    if error:
        await message.reply_text(f"❌ Error Processing File: {error}")
        return

    os.rename(file_path, modified_file_path)
    await message.reply_text("✅ Modifications Applied Successfully!\n📂 Sending modified file...")

    await message.reply_document(modified_file_path, caption="📂 Here is your modified TXT file!")
    os.remove(modified_file_path)
    
    

#===========Start============


# Start command handler
@bot.on_message(filters.command(["start"]))
async def start_command(bot: Client, message: Message):
    # Send a loading message
    loading_message = await bot.send_message(
        chat_id=message.chat.id,
        text="Loading... ⏳🔄"
    )
  
    # Choose a random image URL
    random_image_url = random.choice(image_urls)
    
    # Caption for the image
    caption = (
        "**𝐇𝐞𝐥𝐥𝐨 𝐃𝐞𝐚𝐫 👋!**\n\n"
        "➠ **𝐈 𝐚𝐦 𝐚 𝐓𝐞𝐱𝐭 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐞𝐫 𝐁𝐨𝐭 𝐌𝐚𝐝𝐞 𝐖𝐢𝐭𝐡 ♥️**\n"
        "➠ **Can Extract Videos & PDFs From Your Text File and Upload to Telegram!**\n"
        "➠ **For Guide Use Command /guide 📖**\n\n"
        "➠ **Use /moni Command to Download From TXT File** 📄\n\n"
        "➠ **𝐌𝐚𝐝𝐞 𝐁𝐲:** **[SanjayKagra86](https://t.me/SanjayKagra86)🩷**"
    )

    # Send the image with caption and buttons
    await bot.send_photo(
        chat_id=message.chat.id,
        photo=random_image_url,
        caption=caption,
        reply_markup=keyboard
    )

    # Delete the loading message
    await loading_message.delete()



#===============/Cookies================



# Retrieve the cookies file path from the environment variable or set the default path
COOKIES_FILE_PATH = os.getenv("COOKIES_FILE_PATH", "youtube_cookies.txt")
ADMIN_ID = 5548106944  # Admin ID for restricting the command

@bot.on_message(filters.command("cookies") & filters.private)
async def cookies_handler(client: Client, m: Message):
    """
    Command: /cookies
    Allows the admin to upload or update the cookies file dynamically.
    """
    # Check if the user is the admin 🛑
    if m.from_user.id != ADMIN_ID:
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    await m.reply_text(
        "📂 Please upload the cookies file in .txt format. 📄",
        quote=True
    )

    try:
        # Wait for the admin to send the cookies file ⏳
        input_message: Message = await client.listen(m.chat.id)

        # Validate the uploaded file type (it should be a .txt file) ✅
        if not input_message.document or not input_message.document.file_name.endswith(".txt"):
            await m.reply_text("❌ Invalid file type. Please upload a .txt file.")
            return

        # Download the cookies file to the specified path 💾
        cookies_path = await input_message.download(file_name=COOKIES_FILE_PATH)

        # Read the cookies data from the uploaded file 📑
        with open(cookies_path, 'r') as file:
            cookies_data = file.read()  # Read the cookies data

        # Save the cookies data into youtube_cookies.txt 📝
        with open("youtube_cookies.txt", 'w') as file:
            file.write(cookies_data)  # Overwrite the old cookies with new data

        await input_message.reply_text(
            f"✅ Cookies file has been successfully updated.\n📂 Saved at: `{COOKIES_FILE_PATH}`"
        )

    except Exception as e:
        await m.reply_text(f"⚠️ An error occurred: {str(e)}")



#==========/instacookies===========



# Retrieve the cookies file path from the environment variable or set the default path
INSTAGRAM_COOKIES_PATH = os.getenv("INSTAGRAM_COOKIES_PATH", "instagram_cookies.txt")
ADMIN_ID = 5548106944  # Admin ID for restricting the command

@bot.on_message(filters.command("instacookies") & filters.private)
async def instacookies_handler(client: Client, m: Message):
    """
    Command: /instacookies
    Allows the admin to upload or update the Instagram cookies file dynamically.
    """
    # Check if the user is the admin 🛑
    if m.from_user.id != ADMIN_ID:
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    await m.reply_text(
        "📂 Please upload the Instagram cookies file in .txt format. 📄",
        quote=True
    )

    try:
        # Wait for the admin to send the cookies file ⏳
        input_message: Message = await client.listen(m.chat.id)

        # Validate the uploaded file type (it should be a .txt file) ✅
        if not input_message.document or not input_message.document.file_name.endswith(".txt"):
            await m.reply_text("❌ Invalid file type. Please upload a .txt file.")
            return

        # Download the cookies file to the specified path 💾
        cookies_path = await input_message.download(file_name=INSTAGRAM_COOKIES_PATH)

        # Read the cookies data from the uploaded file 📑
        with open(cookies_path, 'r') as file:
            cookies_data = file.read()  # Read the cookies data

        # Save the cookies data into the Instagram cookies file 📝
        with open(INSTAGRAM_COOKIES_PATH, 'w') as file:
            file.write(cookies_data)  # Overwrite the old cookies with new data

        await input_message.reply_text(
            f"✅ Instagram cookies file has been successfully updated.\n📂 Saved at: `{INSTAGRAM_COOKIES_PATH}`"
        )

    except Exception as e:
        await m.reply_text(f"⚠️ An error occurred: {str(e)}")



#==========Subscription=========


# File paths
SUBSCRIPTION_FILE = "subscription_data.txt"
CHANNELS_FILE = "channels_data.json"

# Admin ID
ADMIN_ID = 5548106944

# Function to read subscription data
def read_subscription_data():
    if not os.path.exists(SUBSCRIPTION_FILE):
        return []
    try:
        with open(SUBSCRIPTION_FILE, "r") as file:
            return [line.strip().split(",") for line in file.readlines()]
    except Exception as error:
        print(f"Error reading subscription data: {error}")
        return []

# Function to read channels data
def read_channels_data():
    if not os.path.exists(CHANNELS_FILE):
        return []
    try:
        with open(CHANNELS_FILE, "r") as file:
            return json.load(file)
    except json.JSONDecodeError:
        print("Error: Channels data contains invalid JSON format.")
        return []
    except Exception as error:
        print(f"Error reading channels data: {error}")
        return []

# Function to write subscription data
def write_subscription_data(data):
    try:
        with open(SUBSCRIPTION_FILE, "w") as file:
            for user in data:
                file.write(",".join(user) + "\n")
    except Exception as error:
        print(f"Error writing subscription data: {error}")

# Function to write channels data
def write_channels_data(data):
    try:
        with open(CHANNELS_FILE, "w") as file:
            json.dump(data, file, indent=4)
    except Exception as error:
        print(f"Error writing channels data: {error}")

# Admin-only decorator
def admin_only(func):
    async def wrapper(client, message: Message):
        if message.from_user.id != ADMIN_ID:
            await message.reply_text("❌ You are not authorized to use this command. Please contact the admin.")
            return
        await func(client, message)
    return wrapper

#=================== GUIDE FOR USERS =====================

@bot.on_message(filters.command("guide"))
async def guide_handler(client: Client, message: Message):
    guide_text = (
        "🌟 **Welcome to the Bot Guide** 🌟\n\n"
        "🔑 **How to Get Started with Premium**:\n\n"
        "🔹 Contact the owner to buy a premium plan. 💰\n"
        "🔹 Once you're a premium user, check your plan anytime with `/myplan`. 🔍\n\n"
        "📖 **Premium User Commands**:\n\n"
        "🔹 `/h2t` - Convert an **HTML file** to a **TXT file**. 📄➡️📜\n"
        "🔹 `/t2t` - Convert plain **text** into a **TXT file**. ✍️➡️📜\n"
        "🔹 `/e2t` - Filter your **TXT file** and extract important details. 🔍📜\n"
        "🔹 `/yt2txt` - Convert a **YouTube playlist URL** into a **TXT file** (Recommended ✅).\n"
        "🔹 `/moni` - Process a `.txt` file with advanced logic. 📂📜\n"
        "   *(Note: Use this command in channels or groups for proper functionality.)*\n"
        "🔹 `/tcut` - Live batch update: New TXT - Old TXT = New Links in TXT. 🔄📜\n"
        "🔹 `/fake_cookie` - Manage or update fake cookies. 🍪\n"
        "🔹 `/audio_notes` - Work with audio notes. 🎵📝\n"
        "🔹 `/frames_notes` - Manage frame-based notes. 🎞️📝\n"
        "🔹 `/combined_notes` - Combine multiple note types. 📑🔗\n"
        "🔹 `/add_channel -100{channel_id}` - Add a channel to the bot. ➕📢\n"
        "🔹 `/remove_channel -100{channel_id}` - Remove a channel from the bot. ❌📢\n"
        "🔹 `/stop` - Stop the bot's current task. 🚫\n"
        "   *(Note: Use this command in channels or groups for proper functionality.)*\n"
        "🔹 `/id` - Get your user ID. 🆔\n"
        "🔹 `/myplan` - View your active premium plan and details. 📋\n\n"
        "⚙️ **Admin Commands**:\n\n"
        "🔹 `/adduser` - Add a user to the premium list. ➕👤\n"
        "🔹 `/removeuser` - Remove a user from the premium list. ❌👤\n"
        "🔹 `/allowed_channels` - List all channels allowed for the bot. 📃\n"
        "🔹 `/cookies` - Manage cookies for browser-based operations. 🍪\n"
        "🔹 `/instacookies` - Add or update cookies for Instagram tasks. 📸🍪\n\n"
        "💡 **General Tips**:\n\n"
        "✨ Use these commands as instructed for the best experience.\n"
        "✨ Admin commands require proper permissions.\n"
        "✨ If you face any issues, contact the bot owner for assistance. 💬\n\n"
        "🤔 **Still have questions?** Feel free to ask! 💡"
    )
    await message.reply_text(guide_text)


#=================== USER COMMANDS =====================

# 1. /adduser - Add a new user to subscription
@bot.on_message(filters.command("adduser") & filters.private)
@admin_only
async def add_user(client, message: Message):
    try:
        _, user_id, expiration_date = message.text.split()
        subscription_data = read_subscription_data()
        subscription_data.append([user_id, expiration_date])
        write_subscription_data(subscription_data)
        await message.reply_text(f"🎉 **User {user_id} added!**\n📅 **Expiration Date**: {expiration_date}")
    except ValueError:
        await message.reply_text("❌ **Invalid command format.**\nUse: `/adduser <user_id> <expiration_date>`")

# 2. /removeuser - Remove a user from subscription
@bot.on_message(filters.command("removeuser") & filters.private)
@admin_only
async def remove_user(client, message: Message):
    try:
        _, user_id = message.text.split()
        subscription_data = read_subscription_data()
        subscription_data = [user for user in subscription_data if user[0] != user_id]
        write_subscription_data(subscription_data)
        await message.reply_text(f"🚫 **User {user_id} removed!**")
    except ValueError:
        await message.reply_text("❌ **Invalid command format.**\nUse: `/removeuser <user_id>`")

# 3. /myplan - Show user's subscription plan
@bot.on_message(filters.command("myplan") & filters.private)
async def my_plan(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    if user_id == str(ADMIN_ID):
        await message.reply_text("✨ **You have permanent access!**\nYou are the admin. 💎")
    elif any(user[0] == user_id for user in subscription_data):
        expiration_date = next(user[1] for user in subscription_data if user[0] == user_id)
        await message.reply_text(
            f"**📅 Your Premium Plan Status**\n\n"
            f"🆔 **User ID**: `{user_id}`\n"
            f"⏳ **Expiration Date**: `{expiration_date}`\n"
            f"🔒 **Status**: *Active*"
        )
    else:
        await message.reply_text("❌ **You are not a premium user.**\nPlease upgrade your plan. 💳")

ADMIN_ID = 5548106944

# Helper function to check admin privilege
def is_admin(user_id):
    return user_id == ADMIN_ID

# Command to show all users (Admin only)
@bot.on_message(filters.command("users") & filters.private)
async def show_users(client, message: Message):
    user_id = message.from_user.id

    # Check if the user is the admin
    if not is_admin(user_id):
        await message.reply_text("❌ You are not authorized to use this command.")
        return

    # Read subscription data
    subscription_data = read_subscription_data()

    # Check if there are any users in the subscription data
    if subscription_data:
        # Prepare the header and user details without markdown formatting
        users_list = "\n".join(
            [f"{idx + 1}.\n"
             f"User ID: {user[0]}\n"
             f"Expiration Date: {user[1]}\n"
             f"———"  # Separator for better readability
             for idx, user in enumerate(subscription_data)]
        )

        # Send the list to the admin
        await message.reply_text(
            f"👥 Current Subscribed Users:\n\n{users_list}"
        )
    else:
        await message.reply_text("ℹ️ No users found in the subscription data.")

# 4. /add_channel - Add channel to the user's allowed list
@bot.on_message(filters.command("add_channel"))
async def add_channel(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text("🚫 **You are not a premium user.**\nPlease subscribe first.")
        return

    try:
        _, channel_id = message.text.split()
        channels = read_channels_data()
        if channel_id not in channels:
            channels.append(channel_id)
            write_channels_data(channels)
            await message.reply_text(f"✅ **Channel {channel_id} added!**")
        else:
            await message.reply_text(f"❗ **Channel {channel_id} is already added.**")
    except ValueError:
        await message.reply_text("❌ **Invalid command format.**\nUse: `/add_channel <channel_id>`")

# 5. /remove_channel - Remove channel from the user's allowed list
@bot.on_message(filters.command("remove_channel"))
async def remove_channel(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text("🚫 **You are not a premium user.**\nPlease subscribe first.")
        return

    try:
        _, channel_id = message.text.split()
        channels = read_channels_data()
        if channel_id in channels:
            channels.remove(channel_id)
            write_channels_data(channels)
            await message.reply_text(f"❌ **Channel {channel_id} removed.**")
        else:
            await message.reply_text(f"⚠️ **Channel {channel_id} not found.**")
    except ValueError:
        await message.reply_text("❌ **Invalid command format.**\nUse: `/remove_channel <channel_id>`")

#=================== ADMIN COMMANDS =====================

# /id Command - Show Group/Channel ID
@bot.on_message(filters.command("id"))
async def id_command(client, message: Message):
    chat_id = message.chat.id
    await message.reply_text(
        f"🎉 **Success!**\n\n"
        f"🆔 **This Group/Channel ID:**\n`{chat_id}`\n\n"
        f"📌 **Use this ID for further requests.**\n\n"
        f"🔗 To link this group/channel, use the following command:\n"
        f"`/add_channel {chat_id}`"
    )

# /allowed_channels - Show all allowed channels (Admin only)
@bot.on_message(filters.command("allowed_channels"))
async def allowed_channels(client, message: Message):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.reply_text("❌ **You are not authorized to use this command.**")
        return

    channels = read_channels_data()
    if channels:
        channels_list = "\n".join([f"📱 - {channel}" for channel in channels])
        await message.reply_text(f"**📋 Allowed Channels:**\n\n{channels_list}")
    else:
        await message.reply_text("ℹ️ **No channels are currently allowed.**")

# /remove_all_channels - Remove all channels (Admin only)
@bot.on_message(filters.command("remove_all_channels"))
async def remove_all_channels(client, message: Message):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.reply_text("❌ **You are not authorized to use this command.**")
        return

    write_channels_data([])
    await message.reply_text("✅ **All channels have been removed successfully.**")

# 6. /stop - Stop the bot process
@bot.on_message(filters.command("stop"))
async def stop_handler(client, message: Message):
    if message.chat.type == "private":
        user_id = str(message.from_user.id)
        subscription_data = read_subscription_data()
        if not any(user[0] == user_id for user in subscription_data):
            await message.reply_text("😔 **You are not a premium user.**\nPlease subscribe to get access! 🔒")
            return
    else:
        channels = read_channels_data()
        if str(message.chat.id) not in channels:
            await message.reply_text("🚫 **You are not a premium user.**\nSubscribe to unlock all features! ✨")
            return

    await message.reply_text("♦️ **Bot Stopped.** Restarting now...", True)
    os.execl(sys.executable, sys.executable, *sys.argv)

# 7. /moni - Moni handler for premium users
@bot.on_message(filters.command("moni"))
async def moni_handler(client: Client, m: Message):
    if m.chat.type == "private":
        user_id = str(m.from_user.id)
        subscription_data = read_subscription_data()
        if not any(user[0] == user_id for user in subscription_data):
            await m.reply_text("❌ **You are not a premium user.**\nPlease upgrade your subscription! 💎")
            return
    else:
        channels = read_channels_data()
        if str(m.chat.id) not in channels:
            await m.reply_text("❗ **You are not a premium user.**\nSubscribe now for exclusive access! 🚀")
            return

    editable = await m.reply_text('💾 **To Download a .txt File, Send Here ⏍**')      

    try:
        input: Message = await client.listen(editable.chat.id)
        
        # Check if the message contains a document and is a .txt file
        if not input.document or not input.document.file_name.endswith('.txt'):
            await m.reply_text("Please send a valid .txt file.")
            return

        # Download the file
        x = await input.download()
        await input.delete(True)

        path = f"./downloads/{m.chat.id}"
        file_name = os.path.splitext(os.path.basename(x))[0]

        # Read and process the file
        with open(x, "r") as f:
            content = f.read().strip()

        lines = content.splitlines()
        links = []

        for line in lines:
            line = line.strip()
            if line:
                link = line.split("://", 1)
                if len(link) > 1:
                    links.append(link)
                    
        os.remove(x)
        print(len(links))

    except:
        await m.reply_text("∝ 𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐟𝐢𝐥𝐞 𝐢𝐧𝐩𝐮𝐭.")
        if os.path.exists(x):
            os.remove(x)

    await editable.edit(
        f"**∝ Total Links Found Are 🔗:** **{len(links)}**\n\n"
        f"**Send From Where You Want To Download. Initial is 1.**"
    )
    input0: Message = await bot.listen(editable.chat.id)
    raw_text = input0.text
    await input0.delete(True)
        
    # This is where you would set up your bot and connect the handle_command function      
    await editable.edit("**Enter Batch Name or send d for grabing from text filename.**")
    input1: Message = await bot.listen(editable.chat.id)
    raw_text0 = input1.text
    await input1.delete(True)
    if raw_text0 == 'd':
        b_name = file_name
    else:
        b_name = raw_text0
        
    await editable.edit("∝ 𝐄𝐧𝐭𝐞𝐫 𝐄𝐞𝐬𝐨𝐥𝐮𝐭𝐢𝐨𝐧 🎬\n☞ 144,240,360,480,720,1080\nPlease Choose Quality")
    input2: Message = await bot.listen(editable.chat.id)
    raw_text2 = input2.text
    await input2.delete(True)
    try:
        if raw_text2 == "144":
            res = "256x144"
        elif raw_text2 == "240":
            res = "426x240"
        elif raw_text2 == "360":
            res = "640x360"
        elif raw_text2 == "480":
            res = "854x480"
        elif raw_text2 == "720":
            res = "1280x720"
        elif raw_text2 == "1080":
            res = "1920x1080" 
        else: 
            res = "UN"
    except Exception:
            res = "UN"
    
    
    await editable.edit("**Do you want to enable hyperlink mode? Send `yes` for hyperlink or `no` for plain text.**")

    # Listen for the user's response (hyperlink preference)
    input3: Message = await bot.listen(editable.chat.id)
    hyperlink_response = input3.text.strip().lower()

    # Delete the user's message after reading it
    await input3.delete()

    # Ask for the user's name
    await editable.edit("**Enter Your Name or send `de` for default name**")
    input_name: Message = await bot.listen(editable.chat.id)
    raw_text3 = input_name.text.strip()

    # Delete the user's message after reading it
    await input_name.delete()

    # Default values
    default_url = "https://t.me/Delhi_Police_Combo_2025_Rwa"
    default_name = "A Broken Guy 💔🥀"  # Default name if user types 'de' or 'De'

    # Final credit generation
    if hyperlink_response == 'yes':
        if raw_text3.lower() == 'de':
            CR = f"[{default_name}]({default_url})"  # Hyperlink with default name
        elif raw_text3:
            CR = f"[{raw_text3}]({default_url})"  # Hyperlink with user input
        else:
            CR = f"[{default_name}]({default_url})"  # Default name if input is empty
    else:
        if raw_text3.lower() == 'de':
            CR = default_name  # Plain text with default name
        elif raw_text3:
            CR = raw_text3  # Plain text with user input
        else:
            CR = default_name  # Default name if input is empty

    # Send the final result
    await editable.edit(f"Your selected credit: {CR}")
   
    await editable.edit("🌄 Now send the Thumb url if don't want thumbnail send no ")
    input6 = message = await bot.listen(editable.chat.id)
    raw_text6 = input6.text
    await input6.delete(True)
    await editable.delete()

    thumb = input6.text
    if thumb.startswith("http://") or thumb.startswith("https://"):
        getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
        thumb = "thumb.jpg"
    else:
        thumb == "no"

    if len(links) == 1:
        count = 1
    else:
        count = int(raw_text)
    
    if len(links) == 1:
        count = 1
    else:
        count = int(raw_text)

    try:
        # Assuming links is a list of lists and you want to process the second element of each sublist
        for i in range(count - 1, len(links)):

            # Replace parts of the URL as needed
            V = links[i][1].replace("file/d/","uc?export=download&id=")\
               .replace("www.youtube-nocookie.com/embed", "youtu.be")\
               .replace("?modestbranding=1", "")\
               .replace("/view?usp=sharing","")\
               .replace("youtube.com/embed/", "youtube.com/watch?v=")
            
            url = "https://" + V
            
            if "acecwply" in url:
                cmd = f'yt-dlp -o "{name}.%(ext)s" -f "bestvideo[height<={raw_text2}]+bestaudio" --hls-prefer-ffmpeg --no-keep-video --remux-video mkv --no-warning "{url}"'
                

            if "visionias" in url:
                async with ClientSession() as session:
                    async with session.get(url, headers={'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9', 'Accept-Language': 'en-US,en;q=0.9', 'Cache-Control': 'no-cache', 'Connection': 'keep-alive', 'Pragma': 'no-cache', 'Referer': 'http://www.visionias.in/', 'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Mode': 'navigate', 'Sec-Fetch-Site': 'cross-site', 'Upgrade-Insecure-Requests': '1', 'User-Agent': 'Mozilla/5.0 (Linux; Android 12; RMX2121) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36', 'sec-ch-ua': '"Chromium";v="107", "Not=A?Brand";v="24"', 'sec-ch-ua-mobile': '?1', 'sec-ch-ua-platform': '"Android"',}) as resp:
                        text = await resp.text()
                        url = re.search(r"(https://.*?playlist.m3u8.*?)\"", text).group(1)

            elif 'classplusapp' in url:
                headers = {
                    'Host': 'api.classplusapp.com',
                    'x-access-token': 'eyJjb3Vyc2VJZCI6IjQ1NjY4NyIsInR1dG9ySWQiOm51bGwsIm9yZ0lkIjo0ODA2MTksImNhdGVnb3J5SWQiOm51bGx9',
                    'user-agent': 'Mobile-Android',
                    'app-version': '1.4.37.1',
                    'api-version': '18',
                    'device-id': '5d0d17ac8b3c9f51',
                    'device-details':'2848b866799971ca_2848b8667a33216c_SDK-30',
                    'accept-encoding': 'gzip, deflate'
                }
                
                params = (('url', f'{url}'), )
                response = requests.get('https://api.classplusapp.com/cams/uploader/video/jw-signed-url', headers=headers, params=params)                
                url = response.json()['url']

            elif "tencdn.classplusapp" in url or "media-cdn-alisg.classplusapp.com" in url or "media-cdn.classplusapp" in url:
             headers = {'Host': 'api.classplusapp.com', 'x-access-token': 'eyJjb3Vyc2VJZCI6IjQ1NjY4NyIsInR1dG9ySWQiOm51bGwsIm9yZ0lkIjo0ODA2MTksImNhdGVnb3J5SWQiOm51bGx9', 'user-agent': 'Mobile-Android', 'app-version': '1.4.37.1', 'api-version': '18', 'device-id': '5d0d17ac8b3c9f51', 'device-details': '2848b866799971ca_2848b8667a33216c_SDK-30', 'accept-encoding': 'gzip'}
             params = (('url', f'{url}'),)
             response = requests.get('https://api.classplusapp.com/cams/uploader/video/jw-signed-url', headers=headers, params=params)
             url = response.json()['url']

            # Sanitizing the name
            name1 = links[i][0].replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").replace("https", "").replace("http", "").strip()
            name = f'{str(count).zfill(3)}) {name1[:60]}'

            if "streamtape.to" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "cdnamz.me" in url:
                # Replace these with your actual values
                user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
                referer = "https://example.com/video-page"
                cookies = "session_id=abc123xyz"

                cmd = f'yt-dlp -o "{name}.mp4" --add-header "User-Agent: {user_agent}" --add-header "Referer: {referer}" --add-header "Cookie: {cookies}" "{url}"'

            elif "m4uplay.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'
    
            elif "gofile.io" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'
  
            elif "bilibili.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "twitch.tv" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "dailymotion.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "facebook.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "tiktok.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "bitchute.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "x.com" in url or "twitter.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

             # Additional platforms added
            elif "vimeo.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "periscope.tv" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "peertube" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'
     
            elif "metacafe.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "archive.org" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "rumble.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "vk.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'
 
            elif "zippyshare.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "coub.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "giphy.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "soundcloud.com" in url:
                cmd = f'yt-dlp -o "{name}.mp3" "{url}"'

            elif "mixcloud.com" in url:
                cmd = f'yt-dlp -o "{name}.mp3" "{url}"'

            elif "flickr.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "xvideos.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "pornhub.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "xhamster.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "redtube.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "tnaflix.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "spankbang.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "beeg.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            elif "youporn.com" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            
            # Handle master.mpd URLs
            elif '/master.mpd' in url:
                id = url.split("/")[-2]
                url = "https://d26g5bnklkwsh4.cloudfront.net/" + id + "/master.m3u8"

            # Sanitizing the name
            name1 = links[i][0].replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").replace("https", "").replace("http", "").strip()
            name = f'{str(count).zfill(3)}) {name1[:60]}'

            # For master.mpd, handle m3u8 URL download
            if "/master.mpd" in url:
                if "https://sec1.pw.live/" in url:
                    url = url.replace("https://sec1.pw.live/", "https://d1d34p8vz63oiq.cloudfront.net/")

                # Command to download m3u8 file
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'
                subprocess.run(cmd, shell=True)
                           
            if "edge.api.brightcove.com" in url:
                bcov = 'bcov_auth=eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJpYXQiOjE3MjQyMzg3OTEsImNvbiI6eyJpc0FkbWluIjpmYWxzZSwiYXVzZXIiOiJVMFZ6TkdGU2NuQlZjR3h5TkZwV09FYzBURGxOZHowOSIsImlkIjoiZEUxbmNuZFBNblJqVEROVmFWTlFWbXhRTkhoS2R6MDkiLCJmaXJzdF9uYW1lIjoiYVcxV05ITjVSemR6Vm10ak1WUlBSRkF5ZVNzM1VUMDkiLCJlbWFpbCI6Ik5Ga3hNVWhxUXpRNFJ6VlhiR0ppWTJoUk0wMVdNR0pVTlU5clJXSkRWbXRMTTBSU2FHRnhURTFTUlQwPSIsInBob25lIjoiVUhVMFZrOWFTbmQ1ZVcwd1pqUTViRzVSYVc5aGR6MDkiLCJhdmF0YXIiOiJLM1ZzY1M4elMwcDBRbmxrYms4M1JEbHZla05pVVQwOSIsInJlZmVycmFsX2NvZGUiOiJOalZFYzBkM1IyNTBSM3B3VUZWbVRtbHFRVXAwVVQwOSIsImRldmljZV90eXBlIjoiYW5kcm9pZCIsImRldmljZV92ZXJzaW9uIjoiUShBbmRyb2lkIDEwLjApIiwiZGV2aWNlX21vZGVsIjoiU2Ftc3VuZyBTTS1TOTE4QiIsInJlbW90ZV9hZGRyIjoiNTQuMjI2LjI1NS4xNjMsIDU0LjIyNi4yNTUuMTYzIn19.snDdd-PbaoC42OUhn5SJaEGxq0VzfdzO49WTmYgTx8ra_Lz66GySZykpd2SxIZCnrKR6-R10F5sUSrKATv1CDk9ruj_ltCjEkcRq8mAqAytDcEBp72-W0Z7DtGi8LdnY7Vd9Kpaf499P-y3-godolS_7ixClcYOnWxe2nSVD5C9c5HkyisrHTvf6NFAuQC_FD3TzByldbPVKK0ag1UnHRavX8MtttjshnRhv5gJs5DQWj4Ir_dkMcJ4JaVZO3z8j0OxVLjnmuaRBujT-1pavsr1CCzjTbAcBvdjUfvzEhObWfA1-Vl5Y4bUgRHhl1U-0hne4-5fF0aouyu71Y6W0eg'
                url = url.split("bcov_auth")[0]+bcov

            if "instagram.com" in url:
                if "/reel/" in url or "/p/" in url or "/tv/" in url:
                    cmd = f'yt-dlp --cookies "{INSTAGRAM_COOKIES_PATH}" -o "{name}.mp4" "{url}"'
                    subprocess.run(cmd, shell=True)
               
            if "youtu" in url:
                ytf = f"b[height<={raw_text2}][ext=mp4]/bv[height<={raw_text2}][ext=mp4]+ba[ext=m4a]/b[ext=mp4]"
            else:
                ytf = f"b[height<={raw_text2}]/bv[height<={raw_text2}]+ba/b/bv+ba"
            
            if "jw-prod" in url:
                cmd = f'yt-dlp -o "{name}.mp4" "{url}"'

            # Special handling for direct downloadable encrypted links
            if "key=" in url or "token=" in url:
                cmd = f'yt-dlp -o "{name}.mp4" --user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36" "{url}"'

            if "embed" in url:
                ytf = f"bestvideo[height<={raw_text2}]+bestaudio/best[height<={raw_text2}]"
                cmd = f'yt-dlp -f "{ytf}" "{url}" -o "{name}.mp4"'
           
            elif "youtube.com" in url or "youtu.be" in url:
                cmd = f'yt-dlp --cookies "{COOKIES_FILE_PATH}" -f "{ytf}" "{url}" -o "{name}.mp4"'

            else:
                cmd = f'yt-dlp -f "{ytf}" "{url}" -o "{name}.mp4"'
        
                
            try:                
                cc = f'**🎥 VIDEO ID: {str(count).zfill(3)}.\n\n📄 Title: {name1} {res} ⎳𝓸𝓿𝓮❥❤️━━╬٨ﮩSanju٨ـﮩـ Love❥.mkv\n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc1 = f'**📁 FILE ID: {str(count).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.pdf \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc2 = f'**📁 FILE ID: {str(count).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.html \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc3 = f'**📷 IMAGE ID: {str(count).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.png \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                                                 
                if "drive" in url:
                    try:
                        ka = await helper.download(url, name)
                        copy = await bot.send_document(chat_id=m.chat.id,document=ka, caption=cc1)
                        count+=1
                        os.remove(ka)
                        time.sleep(1)
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        time.sleep(2)
                        continue
                
                elif ".pdf" in url:
                    try:
                        await asyncio.sleep(2)
                        # Replace spaces with %20 in the URL
                        url = url.replace(" ", "%20")
 
                        # Create a cloudscraper session
                        scraper = cloudscraper.create_scraper()

                        # Send a GET request to download the PDF
                        response = scraper.get(url)

                        # Check if the response status is OK
                        if response.status_code == 200:
                            # Write the PDF content to a file
                            with open(f'{name}.pdf', 'wb') as file:
                                file.write(response.content)

                            # Send the PDF document
                            await asyncio.sleep(2)
                            copy = await bot.send_document(chat_id=m.chat.id, document=f'{name}.pdf', caption=cc1)
                            count += 1

                            # Remove the PDF file after sending
                            os.remove(f'{name}.pdf')
                        else:
                            await m.reply_text(f"Failed to download PDF: {response.status_code} {response.reason}")

                    except FloodWait as e:
                        await m.reply_text(str(e))
                        await asyncio.sleep(2)  # Use asyncio.sleep for non-blocking sleep
                        return  # Exit the function to avoid continuation

                # Handling .ws URLs
                elif ".ws" in url:
                    try:
                        await asyncio.sleep(2)
                        url = url.replace(" ", "%20")
                        scraper = cloudscraper.create_scraper()
                        response = scraper.get(url)
                        response.encoding = 'utf-8'
                        

                        if response.status_code == 200:
                            # Sanitize file name
                            import re
                            safe_name = name.replace(' ', '_')  # Replace spaces with underscores
                            # safe_name = re.sub(r'[^\w\s-]', '', name)  # Remove unsafe characters
                            # safe_name = safe_name.strip().replace(' ', '_')  # Replace spaces with underscores
                            file_path = f"{safe_name}.html"

                            # Write response content to HTML file
                            with open(file_path, "w", encoding="utf-8") as file:
                                file.write(response.text)

                            # Parse and clean content
                            from bs4 import BeautifulSoup
                            with open(file_path, "r", encoding="utf-8") as file:
                                soup = BeautifulSoup(file.read(), "html.parser")
                            clean_text = ' '.join(soup.get_text().split())

                            # Send the cleaned file or use further
                            await asyncio.sleep(2)
                            copy = await bot.send_document(chat_id=m.chat.id, document=file_path, caption=cc2)
                            count += 1

                        else:
                            await m.reply_text(f"Failed to download HTML file: {response.status_code} {response.reason}")

                    except Exception as e:
                        await m.reply_text(f"Error: {str(e)}")

                    finally:
                        # Ensure file cleanup
                        if os.path.exists(file_path):
                            os.remove(file_path)
                        
            
                # Handling image formats (JPEG, PNG, etc.)
                elif any(ext in url.lower() for ext in [".jpg", ".jpeg", ".png"]):
                    try:
                        await asyncio.sleep(2)  # Use asyncio.sleep for non-blocking sleep
                        # Replace spaces with %20 in the URL
                        url = url.replace(" ", "%20")

                        # Create a cloudscraper session for image download
                        scraper = cloudscraper.create_scraper()

                        # Send a GET request to download the image
                        response = scraper.get(url)

                        # Check if the response status is OK
                        if response.status_code == 200:
                            # Write the image content to a file
                            with open(f'{name}.jpg', 'wb') as file:  # Save as JPG (or PNG if you want)
                                file.write(response.content)

                            # Send the image document
                            await asyncio.sleep(2)  # Non-blocking sleep
                            copy = await bot.send_photo(chat_id=m.chat.id, photo=f'{name}.jpg', caption=cc3)
                            count += 1

                            # Remove the image file after sending
                            os.remove(f'{name}.jpg')

                        else:
                            await m.reply_text(f"Failed to download Image: {response.status_code} {response.reason}")

                    except FloodWait as e:
                        await m.reply_text(str(e))
                        await asyncio.sleep(2)  # Use asyncio.sleep for non-blocking sleep
                        return  # Exit the function to avoid continuation

                    except Exception as e:
                        await m.reply_text(f"An error occurred: {str(e)}")
                        await asyncio.sleep(2)  # You can replace this with more specific
                        continue

            
                else:
                    # Enhanced Show message
                    Show = f"""❊⟱ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 ⟱❊ »\n\n📄 **Title:** `{name}`\n⌨ **Quality:** {raw_text2}\n"""
                
                    # Enhanced prog message
                    prog = await m.reply_text(f"""**Downloading Video...**\n\n📄 **Title:** `{name}`\n⌨ **Quality:** {raw_text2}\n\n⚡ **Bot Made By 𝄟✮͢🦋⃟≛⃝m✮⃝oni🩷**""")
               
                    res_file = await helper.download_video(url, cmd, name)
                    filename = res_file
                    await prog.delete(True)
                    await helper.send_vid(bot, m, cc, filename, thumb, name, prog)
                    count += 1
                    time.sleep(1)

            except Exception as e:
                await m.reply_text(
                    f"⌘ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 𝐈𝐧𝐭𝐞𝐫𝐮𝐩𝐭𝐞𝐝\n\n⌘ 𝐍𝐚𝐦𝐞 » {name}\n⌘ 𝐋𝐢𝐧𝐤 » `{url}`"
                )
                continue

    except Exception as e:
        await m.reply_text(e)
    await m.reply_text("🔰Done Boss🔰")



bot.run()
if __name__ == "__main__":
    asyncio.run(main())
