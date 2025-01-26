import os
import time
import datetime
import aiohttp
import aiofiles
import asyncio
import logging
import requests
import tgcrypto
import subprocess
import concurrent.futures

from utils import progress_bar

from pyrogram import Client, filters
from pyrogram.types import Message

import psutil
import zipfile
import yt_dlp
import time
import random
import os

def duration(filename):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                             "format=duration", "-of",
                             "default=noprint_wrappers=1:nokey=1", filename],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT)
    return float(result.stdout)
    
def exec(cmd):
        process = subprocess.run(cmd, stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        output = process.stdout.decode()
        print(output)
        return output
        #err = process.stdout.decode()
def pull_run(work, cmds):
    with concurrent.futures.ThreadPoolExecutor(max_workers=work) as executor:
        print("Waiting for tasks to complete")
        fut = executor.map(exec,cmds)
async def aio(url,name):
    k = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(k, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return k


async def download(url,name):
    ka = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(ka, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return ka



def parse_vid_info(info):
    info = info.strip()
    info = info.split("\n")
    new_info = []
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i.strip()
            i = i.split("|")[0].split(" ",2)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    new_info.append((i[0], i[2]))
            except:
                pass
    return new_info


def vid_info(info):
    info = info.strip()
    info = info.split("\n")
    new_info = dict()
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i.strip()
            i = i.split("|")[0].split(" ",3)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    
                    # temp.update(f'{i[2]}')
                    # new_info.append((i[2], i[0]))
                    #  mp4,mkv etc ==== f"({i[1]})" 
                    
                    new_info.update({f'{i[2]}':f'{i[0]}'})

            except:
                pass
    return new_info



async def run(cmd):
    proc = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE)

    stdout, stderr = await proc.communicate()

    print(f'[{cmd!r} exited with {proc.returncode}]')
    if proc.returncode == 1:
        return False
    if stdout:
        return f'[stdout]\n{stdout.decode()}'
    if stderr:
        return f'[stderr]\n{stderr.decode()}'

    

def old_download(url, file_name, chunk_size = 1024 * 10):
    if os.path.exists(file_name):
        os.remove(file_name)
    r = requests.get(url, allow_redirects=True, stream=True)
    with open(file_name, 'wb') as fd:
        for chunk in r.iter_content(chunk_size=chunk_size):
            if chunk:
                fd.write(chunk)
    return file_name


def human_readable_size(size, decimal_places=2):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if size < 1024.0 or unit == 'PB':
            break
        size /= 1024.0
    return f"{size:.{decimal_places}f} {unit}"


def time_name():
    date = datetime.date.today()
    now = datetime.datetime.now()
    current_time = now.strftime("%H%M%S")
    return f"{date} {current_time}.mp4"

# Extract video URL (optional)
async def extract_video_url(url):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={'User-Agent': 'Mozilla/5.0'}) as resp:
                if resp.status == 200:
                    page_content = await resp.text()
                    video_url_match = re.search(r'(https://.*?\.m3u8)', page_content)
                    if video_url_match:
                        return video_url_match.group(1)
    except Exception as e:
        raise Exception(f"Error in extract_video_url: {e}")


#=====================ZIP FUNCTION===================

# Download and process .zip files
async def download_and_process_file(url, output_file):
    """
    This function downloads a .zip file, extracts its contents,
    and merges the video fragments into a single .mp4 file.
    """
    if ".zip" in url:
        # Download the .zip file
        zip_path = await download_zip(url, output_file)

        # Extract the .zip file
        extract_folder = "extracted_fragments"
        extract_zip(zip_path, extract_folder)

        # Merge video fragments in chunks to avoid memory overload
        merge_fragments_in_chunks(extract_folder, output_file)

        # Cleanup
        os.remove(zip_path)
        for f in os.listdir(extract_folder):
            os.remove(os.path.join(extract_folder, f))
        os.rmdir(extract_folder)


# Function to download the zip file
async def download_zip(url, download_path):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                async with aiofiles.open(download_path, mode='wb') as f:
                    await f.write(await resp.read())
    return download_path


# Function to extract the zip file
def extract_zip(zip_path, extract_to):
    if not os.path.exists(extract_to):
        os.makedirs(extract_to)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)


# Function to merge video fragments into a single MP4 file (chunk by chunk)
def merge_fragments_in_chunks(fragment_folder, output_file, chunk_size=10):
    fragments = sorted([os.path.join(fragment_folder, f) for f in os.listdir(fragment_folder) if f.endswith(('.mp4', '.ts'))])
    
    for i in range(0, len(fragments), chunk_size):
        chunk = fragments[i:i+chunk_size]
        list_file_path = os.path.join(fragment_folder, "chunk_file_list.txt")
        
        with open(list_file_path, "w") as list_file:
            for fragment in chunk:
                list_file.write(f"file '{fragment}'\n")
        
        # Use ffmpeg in streaming mode to merge the chunk
        merge_command = f"ffmpeg -f concat -safe 0 -i {list_file_path} -c copy -f mp4 {output_file}"
        subprocess.run(merge_command, shell=True, check=True)
        
        # Cleanup after merging chunk
        os.remove(list_file_path)


# Monitor Memory Usage
def monitor_memory_usage():
    process = psutil.Process(os.getpid())
    memory_usage = process.memory_info().rss  # in bytes
    print(f"Memory usage: {memory_usage / (1024 * 1024)} MB")
    

# helper.py
async def download_and_send_video(url, name, chat_id, bot, log_channel_id, accept_logs, caption, m):
    """
    Downloads a video from a URL and sends it to the specified chat.
    Handles encrypted video URLs differently if needed.
    """
    try:
        # Check if the URL is for an encrypted video
        if "encrypted" in url:
            # Add specific handling for encrypted videos here if necessary
            print("Handling encrypted video...")
        
        # Download the video
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    video_data = await response.read()
                    video_path = f"{name}.mp4"
                    
                    # Save video to a file
                    with open(video_path, 'wb') as f:
                        f.write(video_data)
                    
                    # Send the video to the user
                    message = await bot.send_video(chat_id=chat_id, video=video_path, caption=caption)
                    
                    # Log the video to a specific channel if required
                    if accept_logs == 1:
                        file_id = message.video.file_id
                        await bot.send_video(chat_id=log_channel_id, video=file_id, caption=caption)
                    
                    # Cleanup: Remove the video file after sending
                    os.remove(video_path)
                else:
                    await m.reply_text(f"Failed to download video. Status code: {response.status}")
    except Exception as e:
        await m.reply_text(f"An error occurred: {str(e)}")

async def download_video(url,cmd, name):
    download_cmd = f'{cmd} -R 25 --fragment-retries 25 --external-downloader aria2c --downloader-args "aria2c: -x 16 -j 32" --cookies youtube_cookies.txt'
    global failed_counter  
    print(download_cmd)
    logging.info(download_cmd)
    k = subprocess.run(download_cmd, shell=True)
    if "visionias" in cmd and k.returncode != 0 and failed_counter <= 10:
        failed_counter += 1
        await asyncio.sleep(5)
        await download_video(url, cmd, name)
    failed_counter = 0
    try:
        if os.path.isfile(name):
            return name
        elif os.path.isfile(f"{name}.webm"):
            return f"{name}.webm"
        name = name.split(".")[0]
        if os.path.isfile(f"{name}.mkv"):
            return f"{name}.mkv"
        elif os.path.isfile(f"{name}.mp4"):
            return f"{name}.mp4"
        elif os.path.isfile(f"{name}.mp4.webm"):
            return f"{name}.mp4.webm"

        return name
    except FileNotFoundError as exc:
        return os.path.isfile.splitext[0] + "." + "mp4"


async def send_doc(bot: Client, m: Message, cc, ka, cc1, prog, count, name, thumb=None):
    reply = await m.reply_text(f"Uploading » `{name}`")
    time.sleep(1)
    start_time = time.time()

    # Handle thumbnail logic (if provided)
    try:
        if thumb is None or thumb == "no":
            # No thumbnail is provided, proceed without a thumbnail
            thumbnail = None
        elif thumb.lower().startswith("http://") or thumb.lower().startswith("https://"):
            # If the thumbnail is a valid URL, download it
            getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
            thumbnail = "thumb.jpg"
        else:
            # Assume thumb is a valid file path
            thumbnail = thumb
    except Exception as e:
        # Fallback in case of an error
        thumbnail = None
        await m.reply_text(f"Error setting thumbnail: {str(e)}")

    # Send the document (with or without thumbnail)
    try:
        await m.reply_document(ka, caption=cc1, thumb=thumbnail)
        count += 1
    except Exception as e:
        await m.reply_text(f"Error uploading document: {str(e)}")

    # Cleanup and finalize
    await reply.delete(True)
    time.sleep(1)
    os.remove(ka)
    if thumbnail and os.path.exists("thumb.jpg"):
        os.remove("thumb.jpg")
    time.sleep(3)


# Updated Emoji List with animals and more beautiful emojis
EMOJIS = [
    "🦁", "🐶", "🐼", "🐱", "👻", "🐻‍❄️", "☁️", "🚹", "🚺", "🐠", "🦋",  # Animals
    "🐵", "🐔", "🐧", "🦓", "🐘", "🦒", "🐍", "🐅", "🦄", "🦝",  # More animals
    "🐨", "🐸", "🐙", "🦔", "🦢", "🐗", "🐃", "🦏", "🦓", "🦣",  # More animals
    "🌸", "🌷", "🌺", "🌻", "🌼", "💐", "🍀", "🌿", "🌞", "🌈",  # Beautiful flowers and nature
    "💮", "🌹", "🌴", "🌲", "🌳", "🍃", "🌾", "🍁", "🌻", "🌼",  # More nature symbols and flowers
    "🌺", "🌸", "🍃", "🌑", "🌟", "✨", "🌙", "🌌", "🌠", "🎆",  # More nature and beautiful symbols
    "🪐", "🌍", "🌎", "🌏", "💫", "🌞", "🌛", "🌜", "🌏", "🌈",  # Celestial & Cosmic emojis
    "🦄", "🍃", "🌙", "🌿", "🌜", "🌼", "💖", "💗", "💓", "🌟",  # Sparkling and colorful
    "💎", "💍", "🌹", "🪴", "🌷", "🌼", "🌸", "🌺", "🪻", "🌿"   # Beautiful and elegant nature emojis
]
emoji_counter = 0  # Initialize a global counter
sent_emojis = []  # List to keep track of sent emojis for deletion
sent_times = []  # List to store timestamps when emojis are sent

def get_next_emoji():
    """Retrieve the next emoji from the list."""
    global emoji_counter
    emoji = EMOJIS[emoji_counter]
    emoji_counter = (emoji_counter + 1) % len(EMOJIS)  # Cycle through the list
    return emoji

async def send_vid(bot: Client, m: Message, cc, filename, thumb, name, prog):
    # Generate thumbnail using ffmpeg (only if necessary)
    subprocess.run(f'ffmpeg -i "{filename}" -ss 00:00:01 -vframes 1 "{filename}.jpg"', shell=True)
    await prog.delete(True)
    reply = await m.reply_text(f"**⥣ Uploading...** » `{name}`")

    # Set thumbnail based on the provided thumb (user choice)
    try:
        if thumb is None or thumb == "no":
            # If no thumbnail is provided or 'no' is selected, use the generated one from ffmpeg
            thumbnail = f"{filename}.jpg"
        elif thumb.lower().startswith("http://") or thumb.lower().startswith("https://"):
            # If URL is provided, download and use it as the thumbnail
            getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
            thumbnail = "thumb.jpg"
        else:
            # If it's a file path, assume it's the correct thumbnail
            thumbnail = thumb

    except Exception as e:
        # In case of an error, fallback to a default thumbnail
        await m.reply_text(f"Error setting thumbnail: {str(e)}")
        thumbnail = "https://i.ibb.co/56QnPWX/file-7074.jpg"  # Set a default thumbnail URL

    # Assuming duration function is implemented
    dur = int(duration(filename))

    start_time = time.time()

    try:
        # Send the video with the selected thumbnail
        await m.reply_video(filename, caption=cc, supports_streaming=True, height=720, width=1280, thumb=thumbnail, duration=dur, progress=progress_bar, progress_args=(reply, start_time))
    except Exception:
        # If video sending fails, send the document instead
        await m.reply_document(filename, caption=cc, progress=progress_bar, progress_args=(reply, start_time))

    # Send an emoji after video upload
    emoji = get_next_emoji()
    emoji_message = await m.reply_text(emoji)

    # Track the sent emoji and its timestamp
    sent_emojis.append(emoji_message)
    sent_times.append(time.time())  # Save the current timestamp

    # Clean up old emojis (older than 30 seconds)
    await cleanup_old_emojis()

    # Clean up files after sending
    os.remove(filename)
    os.remove(f"{filename}.jpg")
    await reply.delete(True)
