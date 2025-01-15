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
from base64 import b64decode
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

from utils import progress_bar
from pyrogram import Client, filters
from pyrogram.types import Message
import yt_dlp
import random


def duration(filename):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                             "format=duration", "-of",
                             "default=noprint_wrappers=1:nokey=1", filename],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return float(result.stdout)


def exec(cmd):
    process = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output = process.stdout.decode()
    return output


def pull_run(work, cmds):
    with concurrent.futures.ThreadPoolExecutor(max_workers=work) as executor:
        executor.map(exec, cmds)


async def aio(url, name):
    k = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(k, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return k


async def download(url, name):
    ka = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(ka, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return ka


def parse_vid_info(info):
    info = info.strip().split("\n")
    new_info, temp = [], []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i = i.strip().split("|")[0].split(" ", 2)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    new_info.append((i[0], i[2]))
            except:
                pass
    return new_info


def vid_info(info):
    info = info.strip().split("\n")
    new_info, temp = {}, []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i = i.strip().split("|")[0].split(" ", 3)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    new_info.update({f'{i[2]}': f'{i[0]}'})
            except:
                pass
    return new_info


# Decrypt file function
def decrypt_file(encrypted_file_path, output_file_path, key):
    try:
        iv = "fedcba9876543210".encode("utf8")
        with open(encrypted_file_path, 'rb') as f:
            encoded_data = f.read()
        decoded_data = b64decode(encoded_data)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted_data = unpad(cipher.decrypt(decoded_data), AES.block_size)
        with open(output_file_path, 'wb') as f:
            f.write(decrypted_data)
        return output_file_path
    except:
        return None


# Download and decrypt video function
async def download_and_decrypt_video(url, name):
    try:
        key = url.split('*')[-1].encode("utf8")
        encrypted_file_path = await download(url, name)
        if not encrypted_file_path:
            return None
        decrypted_file_path = encrypted_file_path.replace(".encrypted", ".mp4")
        return decrypt_file(encrypted_file_path, decrypted_file_path, key)
    except:
        return None


async def run(cmd):
    proc = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    stdout, stderr = await proc.communicate()
    if proc.returncode == 1:
        return False
    if stdout:
        return stdout.decode()
    if stderr:
        return stderr.decode()


def old_download(url, file_name, chunk_size=1024 * 10):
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


async def send_doc(bot: Client, m: Message, cc, ka, cc1, prog, count, name):
    reply = await m.reply_text(f"Uploading » `{name}`")
    time.sleep(1)
    start_time = time.time()
    await m.reply_document(ka, caption=cc1)
    count += 1
    await reply.delete(True)
    time.sleep(1)
    os.remove(ka)
    time.sleep(3)


# Emoji list and helpers
EMOJIS = [
    "🦁", "🐶", "🐼", "🐱", "👻", "🐻‍❄️", "☁️", "🚹", "🚺", "🐠", "🦋",
    "🐵", "🐔", "🐧", "🦓", "🐘", "🦒", "🐍", "🐅", "🦄", "🦝",
    "🐨", "🐸", "🐙", "🦔", "🦢", "🐗", "🐃", "🦏", "🦓", "🦣",
    "🌸", "🌷", "🌺", "🌻", "🌼", "💐", "🍀", "🌿", "🌞", "🌈",
    "💮", "🌹", "🌴", "🌲", "🌳", "🍃", "🌾", "🍁", "🌻", "🌼",
    "🌺", "🌸", "🍃", "🌑", "🌟", "✨", "🌙", "🌌", "🌠", "🎆",
    "🪐", "🌍", "🌎", "🌏", "💫", "🌞", "🌛", "🌜", "🌏", "🌈",
    "🦄", "🍃", "🌙", "🌿", "🌜", "🌼", "💖", "💗", "💓", "🌟",
    "💎", "💍", "🌹", "🪴", "🌷", "🌼", "🌸", "🌺", "🪻", "🌿"
]
emoji_counter = 0
sent_emojis = []
sent_times = []


def get_next_emoji():
    global emoji_counter
    emoji = EMOJIS[emoji_counter]
    emoji_counter = (emoji_counter + 1) % len(EMOJIS)
    return emoji


async def send_vid(bot: Client, m: Message, cc, filename, thumb, name, prog):
    subprocess.run(f'ffmpeg -i "{filename}" -ss 00:00:01 -vframes 1 "{filename}.jpg"', shell=True)
    await prog.delete(True)
    reply = await m.reply_text(f"**⥣ Uploading...** » `{name}`")
    try:
        if thumb == "no":
            thumbnail = f"{filename}.jpg"
        else:
            thumbnail = thumb
    except Exception as e:
        await m.reply_text(str(e))

    dur = int(duration(filename))
    start_time = time.time()

    try:
        await m.reply_video(filename, caption=cc, supports_streaming=True, height=720, width=1280,
                            thumb=thumbnail, duration=dur, progress=progress_bar, progress_args=(reply, start_time))
    except Exception:
        await m.reply_document(filename, caption=cc, progress=progress_bar, progress_args=(reply, start_time))

    emoji = get_next_emoji()
    emoji_message = await m.reply_text(emoji)
    sent_emojis.append(emoji_message)
    sent_times.append(time.time())
    await cleanup_old_emojis()

    os.remove(filename)
    os.remove(f"{filename}.jpg")
    await reply.delete(True)


async def cleanup_old_emojis():
    current_time = time.time()
    for i in range(len(sent_emojis) - 1, -1, -1):
        if current_time - sent_times[i] > 60:
            await sent_emojis[i].delete()
            del sent_emojis[i]
            del sent_times[i]
