import os
import base64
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

async def extract_video_url(url):
    """
    Extracts the video URL (e.g., .m3u8) from a ww9.pornhd3x.tv page.
    Args:
        url (str): The page URL to scrape.
    Returns:
        str: The direct video URL (if found), or None.
    """
    try:
        async with ClientSession() as session:
            async with session.get(url, headers={'User-Agent': 'Mozilla/5.0'}) as resp:
                if resp.status == 200:
                    page_content = await resp.text()
                    video_url_match = re.search(r'(https://.*?\.m3u8)', page_content)
                    if video_url_match:
                        return video_url_match.group(1)
                    else:
                        print("No video URL found in the page content.")
                        return None
                else:
                    print(f"Failed to fetch page: {resp.status}")
                    return None
    except Exception as e:
        print(f"Error in extract_video_url: {e}")
        return None

#New Update... 10GB
async def download_and_send_video(url, name, chat_id, bot, log_channel_id, accept_logs, caption, m):
    """
    Streams a video from a URL and sends it directly to Telegram without saving it permanently to disk.
    """
    try:
        # Create a temporary file for streaming
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name

        # Stream chunks from the URL into the temp file
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    async with aiofiles.open(temp_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(4 * 1024 * 1024):  # 4 MB chunks
                            await f.write(chunk)
                else:
                    await m.reply_text(f"Failed to download video. Status code: {response.status}")
                    os.remove(temp_path)
                    return

        # Send the video to Telegram
        message = await bot.send_video(chat_id=chat_id, video=temp_path, caption=caption)

        # Log the video to a specific channel if required
        if accept_logs == 1:
            file_id = message.video.file_id
            await bot.send_video(chat_id=log_channel_id, video=file_id, caption=caption)

        # Cleanup temporary file
        os.remove(temp_path)

    except Exception as e:
        await m.reply_text(f"An error occurred: {str(e)}")
        try:
            os.remove(temp_path)
        except:
            pass

async def download_video(url, cmd, name):
    # Only add --cookies if file exists AND cmd does not already have one AND
    # the caller did not explicitly request a cookieless run (--no-cookies).
    # NOTE: passing cookies makes yt-dlp SKIP the android_vr / tv_simply YouTube
    # clients, which are currently the only ones that reliably return formats.
    extra = " -R 25 --fragment-retries 25"
    is_yt = any(d in (url or "") for d in ("youtube.com", "youtu.be", "youtube-nocookie.com"))
    if ("--cookies" not in cmd and "--no-cookies" not in cmd
            and os.path.exists("youtube_cookies.txt")):
        extra += ' --cookies youtube_cookies.txt'
    # YouTube (2026): yt-dlp needs an external JS runtime to solve the n/sig
    # challenge, otherwise every adaptive format is dropped and the download
    # dies with "Requested format is not available". Auto-inject the solver
    # for ANY youtube command that forgot it.
    # PO Token provider: without it YouTube returns zero formats on datacenter
    # IPs ("Requested format is not available") or demands a bot check.
    if is_yt and "youtubepot-bgutilhttp" not in cmd:
        try:
            from pot_provider import ensure_pot_provider
            _pot = ensure_pot_provider()
            if _pot:
                extra += f' --extractor-args "youtubepot-bgutilhttp:base_url={_pot}"'
        except Exception as _e:
            logging.warning(f"POT provider unavailable: {_e}")
    if is_yt and "--proxy" not in cmd and os.environ.get("YTDLP_PROXY", "").strip():
        extra += f' --proxy "{os.environ["YTDLP_PROXY"].strip()}"'
    if is_yt and "--remote-components" not in cmd:
        try:
            import shutil as _sh2
            if _sh2.which("deno"):
                extra += " --remote-components ejs:github"
            elif _sh2.which("node") or _sh2.which("nodejs"):
                extra += " --remote-components ejs:npm"
        except Exception:
            pass
    # aria2c breaks YouTube DASH fragment downloads more often than it helps
    if "--external-downloader" not in cmd and not is_yt:
        try:
            import shutil as _sh
            if _sh.which("aria2c"):
                extra += ' --external-downloader aria2c --downloader-args "aria2c: -x 1 -s 1 -j 16 -k 1M --max-tries=10 --retry-wait=2 --connect-timeout=30 --timeout=60"'
        except Exception:
            pass


    download_cmd = f'{cmd}{extra}'
    global failed_counter
    print(download_cmd)
    logging.info(download_cmd)
    # Never block Pyrogram's asyncio loop while yt-dlp is extracting/downloading.
    # A blocking subprocess made Telegram ping/network tasks stop and Koyeb then
    # reported the bot process as exit 255 during long YouTube extractions.
    process = await asyncio.create_subprocess_shell(download_cmd)
    returncode = await process.wait()
    logging.info("Downloader exited with code %s", returncode)
    if "visionias" in cmd and returncode != 0 and failed_counter <= 10:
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


async def send_doc(bot: Client, m: Message,cc,ka,cc1,prog,count,name):
    reply = await m.reply_text(f"Uploading » `{name}`")
    time.sleep(1)
    start_time = time.time()
    await m.reply_document(ka,caption=cc1)
    count+=1
    await reply.delete (True)
    time.sleep(1)
    os.remove(ka)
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


async def send_vid(bot: Client, m: Message, cc, filename, thumb, name, prog, key=None):
    # Step 1: Decrypt video if key is provided
    if key:
        try:
            # Decode the Base64 key if needed
            try:
                decoded_key = base64.b64decode(key).decode('utf-8')
            except Exception:
                decoded_key = key  # If already decoded

            decrypted_filename = f"decrypted_{filename}"
            decrypt_command = f'ffmpeg -decryption_key {decoded_key} -i "{filename}" -c copy "{decrypted_filename}"'
            subprocess.run(decrypt_command, shell=True)
            filename = decrypted_filename
        except Exception as e:
            await m.reply_text(f"Decryption Error: {e}")
            return

    # Step 2: Create thumbnail
    subprocess.run(f'ffmpeg -i "{filename}" -ss 00:00:01 -vframes 1 "{filename}.jpg"', shell=True)
    await prog.delete(True)
    reply = await m.reply_text(f"**⥣ Uploading...** » `{name}`")
    
    try:
        # Determine effective thumbnail path
        if thumb and thumb != "no" and os.path.exists(thumb):
            thumbnail = thumb
        elif os.path.exists(f"{filename}.jpg"):
            thumbnail = f"{filename}.jpg"
        else:
            thumbnail = None  # Telegram will auto-generate
    except Exception as e:
        await m.reply_text(str(e))
        return

    dur = int(duration(filename))
    start_time = time.time()

    try:
        if thumbnail:
            await m.reply_video(filename, caption=cc, supports_streaming=True, height=720, width=1280, thumb=thumbnail, duration=dur, progress=progress_bar, progress_args=(reply, start_time))
        else:
            await m.reply_video(filename, caption=cc, supports_streaming=True, height=720, width=1280, duration=dur, progress=progress_bar, progress_args=(reply, start_time))
    except Exception:
        await m.reply_document(filename, caption=cc, progress=progress_bar, progress_args=(reply, start_time))

    emoji = get_next_emoji()
    emoji_message = await m.reply_text(emoji)
    
    sent_emojis.append(emoji_message)
    sent_times.append(time.time())

    await cleanup_old_emojis()

    # Clean up files after sending
    os.remove(filename)
    try:
        os.remove(f"{filename}.jpg")
    except Exception:
        pass
        
    await reply.delete(True)

async def cleanup_old_emojis():
    """Delete emojis that were sent more than 30 seconds ago."""
    current_time = time.time()
    for i in range(len(sent_emojis) - 1, -1, -1):  # Loop in reverse to delete old emojis
        if current_time - sent_times[i] > 30:  # 30 seconds
            await sent_emojis[i].delete()
            # Remove the emoji and timestamp from the lists
            del sent_emojis[i]
            del sent_times[i]

