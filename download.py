# download.py - Combined Version with Original Messages
import asyncio
import os
import re
import time
import json
import aiohttp
import pathlib
import subprocess
import hashlib
from typing import Dict, List, Tuple, Optional
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ParseMode
import aiofiles
from PIL import Image
import random

# Config
DOWNLOADS_DIR = "downloads"
TEMP_DIR = "temp"
os.makedirs(DOWNLOADS_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# Global download sessions
DOWNLOAD_SESSIONS: Dict[int, Dict] = {}

# Track downloaded files to avoid duplicates
DOWNLOADED_FILES: Dict[str, List[str]] = {}

# Regex patterns
URL_RE = re.compile(r"https?://\S+")
QUALITY_RE = re.compile(r'(\d+)p?')
RANGE_RE = re.compile(r'(\d+)(?:-(\d+))?')

def sanitize_filename(s: str) -> str:
    """Sanitize filename by removing invalid characters"""
    return re.sub(r'[\\/*?:"<>|]', "_", s).strip()[:180]

def parse_txt_lines(path: str) -> List[Tuple[str, str]]:
    """Parse TXT file lines and extract title: URL pairs"""
    out = []
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for raw in f:
                line = raw.strip()
                if not line:
                    continue
                # Support both "title: url" and direct URL formats
                if ':' in line:
                    parts = line.split(':', 1)
                    title = parts[0].strip()
                    url_match = URL_RE.search(parts[1])
                else:
                    title = "Untitled"
                    url_match = URL_RE.search(line)
                
                if url_match:
                    url = url_match.group(0).rstrip('.,;')
                    out.append((title, url))
    except Exception as e:
        print(f"Error parsing TXT file: {e}")
    return out

def parse_range_input(range_str: str, total_entries: int) -> List[int]:
    """Parse user range input like '1', '10', '1-5'"""
    if not range_str:
        return list(range(1, total_entries + 1))
    
    range_str = range_str.strip()
    match = RANGE_RE.match(range_str)
    
    if not match:
        return list(range(1, total_entries + 1))
    
    start_str, end_str = match.groups()
    
    if end_str:  # Range format: 1-5
        start = int(start_str)
        end = int(end_str)
        if start < 1:
            start = 1
        if end > total_entries:
            end = total_entries
        return list(range(start, end + 1))
    else:  # Single number format: 10
        start = int(start_str)
        if start < 1:
            start = 1
        if start > total_entries:
            start = total_entries
        return list(range(start, total_entries + 1))

def extract_links_from_json(json_obj) -> List[Dict]:
    """Extract video and PDF links from JSON response - Use wrapper URLs"""
    items = []
    try:
        if isinstance(json_obj, dict) and json_obj.get("success"):
            data = json_obj.get("data", {})
            links = data.get("links", [])
            
            for link in links:
                if isinstance(link, dict):
                    link_type = link.get("type", "").lower()
                    title = link.get("title", "")
                    quality = link.get("quality", "")
                    
                    # VIDEO: Use wrapper URL (url) instead of originalUrl
                    if link_type == "video":
                        wrapper_url = link.get("url")  # Use wrapper URL
                        if wrapper_url:
                            items.append({
                                "type": "video",
                                "title": title,
                                "url": wrapper_url,  # Use wrapper URL now
                                "quality": quality,
                                "display_url": wrapper_url
                            })
                    
                    # PDF: Use wrapper URL (url) instead of direct PDF URL
                    elif link_type == "pdf":
                        wrapper_url = link.get("url", "")  # Use wrapper URL
                        if wrapper_url:
                            items.append({
                                "type": "pdf",
                                "title": title,
                                "url": wrapper_url,  # Use wrapper URL now
                                "quality": "pdf"
                            })
        
        return items
    except Exception as e:
        print(f"Error extracting links from JSON: {e}")
        return []

def match_txt_title_with_json(txt_title: str, json_links: List[Dict]) -> List[Dict]:
    """Match TXT title with JSON response titles and return filtered links"""
    matched_links = []
    
    # Clean the TXT title for comparison
    clean_txt_title = txt_title.lower().strip()
    
    for link in json_links:
        json_title = link.get('title', '').lower()
        
        # Check if TXT title is contained in JSON title or vice versa
        if (clean_txt_title in json_title or 
            json_title in clean_txt_title or
            any(word in json_title for word in clean_txt_title.split() if len(word) > 3)):
            matched_links.append(link)
    
    # If no matches found, return all links (fallback)
    return matched_links if matched_links else json_links

def is_already_downloaded(file_hash: str, session_id: str) -> bool:
    """Check if file is already downloaded in current session"""
    if session_id not in DOWNLOADED_FILES:
        DOWNLOADED_FILES[session_id] = []
    return file_hash in DOWNLOADED_FILES[session_id]

def mark_as_downloaded(file_hash: str, session_id: str):
    """Mark file as downloaded in current session"""
    if session_id not in DOWNLOADED_FILES:
        DOWNLOADED_FILES[session_id] = []
    DOWNLOADED_FILES[session_id].append(file_hash)

def create_file_hash(url: str, quality: str) -> str:
    """Create unique hash for file to avoid duplicates"""
    return hashlib.md5(f"{url}_{quality}".encode()).hexdigest()

async def generate_video_thumbnail(video_path: str, output_path: str) -> bool:
    """Generate thumbnail from video frame using FFmpeg"""
    try:
        # Get video duration
        cmd_duration = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", video_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd_duration,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            duration = float(stdout.decode().strip())
            # Capture frame at random time between 10% and 30% of video duration
            frame_time = max(1, duration * random.uniform(0.1, 0.3))
        else:
            frame_time = 5  # Default to 5 seconds
        
        # Generate thumbnail
        cmd_thumbnail = [
            "ffmpeg", "-y", "-ss", str(frame_time), "-i", video_path,
            "-vframes", "1", "-q:v", "2",
            "-vf", "scale=320:-1",
            output_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd_thumbnail,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()
        
        return process.returncode == 0 and os.path.exists(output_path)
        
    except Exception as e:
        print(f"Thumbnail generation error: {e}")
        return False

async def get_video_duration(video_path: str) -> int:
    """Get video duration in seconds"""
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", video_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            return int(float(stdout.decode().strip()))
    except Exception as e:
        print(f"Error getting video duration: {e}")
    
    return 0

async def stream_download(session: aiohttp.ClientSession, url: str, dest_path: str, progress_cb=None):
    """Download file with progress tracking"""
    dest = pathlib.Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = str(dest) + ".part"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "*/*",
        "Accept-Encoding": "identity"
    }
    current_size = 0
    
    # Resume support
    if os.path.exists(tmp_path):
        current_size = os.path.getsize(tmp_path)
        if current_size > 0:
            headers["Range"] = f"bytes={current_size}-"
    
    start_time = time.time()
    
    try:
        print(f"📥 Starting download: {url}")
        async with session.get(url, headers=headers, timeout=60) as response:
            if response.status not in [200, 206]:
                raise Exception(f"HTTP {response.status}: {response.reason}")
            
            total_size = current_size + int(response.headers.get("Content-Length", 0))
            print(f"📊 Total size: {total_size} bytes")
            
            mode = "ab" if current_size > 0 else "wb"
            downloaded = current_size
            
            with open(tmp_path, mode) as file:
                async for chunk in response.content.iter_chunked(1024 * 64):
                    if not chunk:
                        continue
                    file.write(chunk)
                    downloaded += len(chunk)
                    
                    if progress_cb:
                        elapsed = max(0.001, time.time() - start_time)
                        speed = downloaded / elapsed
                        await progress_cb(downloaded, total_size, speed, elapsed)
            
            # Rename temporary file to final name
            os.replace(tmp_path, str(dest))
            print(f"✅ File downloaded successfully: {dest_path} ({downloaded} bytes)")
            return str(dest)
            
    except Exception as e:
        # Clean up temporary file on error
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        print(f"❌ Download error for {url}: {e}")
        raise e

async def download_with_ytdlp(url: str, output_path: str, quality: str = "best"):
    """Download video using yt-dlp (fallback when FFmpeg fails)"""
    try:
        import yt_dlp
        
        ydl_opts = {
            'outtmpl': output_path.replace('.mp4', '') + '.%(ext)s',
            'format': f'best[height<={quality.replace("p", "")}]' if quality != "best" else 'best',
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # Find the actual downloaded file
        base_name = output_path.replace('.mp4', '')
        for ext in ['.mp4', '.mkv', '.webm', '.flv']:
            if os.path.exists(base_name + ext):
                if ext != '.mp4':
                    # Rename to .mp4
                    os.rename(base_name + ext, output_path)
                return output_path
        
        return output_path if os.path.exists(output_path) else None
        
    except Exception as e:
        print(f"❌ yt-dlp download failed: {e}")
        return None

async def ffmpeg_hls_to_mp4(input_url: str, output_path: str, progress_cb=None):
    """Convert HLS stream to MP4 using ffmpeg with fallback"""
    output_path = pathlib.Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Try FFmpeg first
    try:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", input_url,
            "-c", "copy",
            "-movflags", "+faststart",
            str(output_path)
        ]
        
        print(f"🎥 Converting HLS to MP4 with FFmpeg: {input_url}")
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        start_time = time.time()
        
        # Monitor process and update progress
        while True:
            if process.returncode is not None:
                break
            
            await asyncio.sleep(2)
            
            if progress_cb:
                elapsed = time.time() - start_time
                await progress_cb(None, None, None, elapsed)
            
            try:
                process.poll()
            except:
                break
        
        # Wait for process to complete
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            print(f"✅ HLS conversion complete: {output_path}")
            return str(output_path)
        else:
            print(f"⚠️ FFmpeg failed, trying yt-dlp...")
            
    except Exception as e:
        print(f"⚠️ FFmpeg not available: {e}")
    
    # Fallback to yt-dlp
    print(f"🔄 Trying yt-dlp for: {input_url}")
    result = await download_with_ytdlp(input_url, str(output_path))
    if result:
        print(f"✅ yt-dlp download successful: {result}")
        return result
    else:
        raise RuntimeError("Both FFmpeg and yt-dlp failed to download the video")

def select_best_quality(video_items: List[Dict], preferred_quality: str) -> Optional[Dict]:
    """Select the best quality video based on preference"""
    if not video_items:
        return None
    
    def extract_quality_number(quality_str):
        if not quality_str:
            return 0
        match = QUALITY_RE.search(str(quality_str))
        return int(match.group(1)) if match else 0
    
    preferred_num = extract_quality_number(preferred_quality)
    
    # Sort by quality (descending)
    sorted_items = sorted(video_items, key=lambda x: extract_quality_number(x.get('quality')), reverse=True)
    
    # Try to find exact match first
    for item in sorted_items:
        if extract_quality_number(item.get('quality')) == preferred_num:
            return item
    
    # Find closest lower quality
    for item in sorted_items:
        if extract_quality_number(item.get('quality')) <= preferred_num:
            return item
    
    # Fallback to highest available quality
    return sorted_items[0] if sorted_items else None

def detect_link_type_from_txt(txt_url: str) -> str:
    """Detect if TXT URL is for video or PDF based on URL pattern"""
    if any(keyword in txt_url.lower() for keyword in ['video', 'm3u8', 'stream', 'playlist']):
        return "video"
    elif any(keyword in txt_url.lower() for keyword in ['pdf', 'document', 'file']):
        return "pdf"
    else:
        return "unknown"

class DownloadManager:
    def __init__(self, app: Client):
        self.app = app
        self.main_message_id = None
    
    async def handle_txt_command(self, client: Client, message: Message):
        """Handle /txt command - start TXT download process"""
        chat_id = message.chat.id
        DOWNLOAD_SESSIONS[chat_id] = {
            "step": "await_txt", 
            "owner": message.from_user.id,
            "start_time": time.time(),
            "session_id": f"{chat_id}_{int(time.time())}",
            "file_counter": 1  # File counter for unique file IDs
        }
        
        welcome_text = """
📁 **TXT File Downloader**

Send me a `.txt` file containing your course links.

**Format:** Each line should contain:
`Title: URL`

**Example:**
```

Class Links : https://auto-regenrate-links.vercel.app/extract-links?url=...

```

I'll extract and download all videos and PDFs for you! 🚀
        """
        
        # Send main message and store its ID
        main_msg = await message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN)
        self.main_message_id = main_msg.id
        DOWNLOAD_SESSIONS[chat_id]["main_message_id"] = main_msg.id
    
    async def _update_main_message(self, client: Client, chat_id: int, text: str):
        """Update the main message instead of sending new ones"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if not session or "main_message_id" not in session:
            return
        
        try:
            await client.edit_message_text(
                chat_id=chat_id,
                message_id=session["main_message_id"],
                text=text,
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception as e:
            print(f"Error updating main message: {e}")
    
    async def handle_txt_document(self, client: Client, message: Message):
        """Handle TXT document upload"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "await_txt":
            return False
        
        document = message.document
        if not document.file_name.lower().endswith(".txt"):
            await self._update_main_message(client, chat_id, "❌ Please send a `.txt` file.")
            return True
        
        # Download the TXT file
        temp_path = os.path.join(TEMP_DIR, f"{chat_id}_{int(time.time())}_{sanitize_filename(document.file_name)}")
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        
        await self._update_main_message(client, chat_id, "📥 Downloading TXT file...")
        await message.download(file_name=temp_path)
        
        await self._update_main_message(client, chat_id, "🔍 Parsing TXT file...")
        
        # Parse TXT file - COUNT TXT LINKS, NOT JSON LINKS
        entries = parse_txt_lines(temp_path)
        if not entries:
            await self._update_main_message(client, chat_id, "❌ No valid URLs found in the TXT file.")
            DOWNLOAD_SESSIONS.pop(chat_id, None)
            os.remove(temp_path)
            return True
        
        # Count links from TXT file (not JSON)
        total_links = len(entries)
        
        # Update session with TXT entries
        session.update({
            "step": "ask_settings",
            "txt_path": temp_path,
            "txt_filename": document.file_name,
            "entries": entries,
            "total_links": total_links,
            "all_entries": entries
        })
        
        # Ask for settings mode
        settings_text = f"""
📊 **TXT File Analysis Complete**

📝 **Total Links Found:** `{total_links}`

**⚙️ Choose Settings Mode:**

• **Default Settings:** Start from 1, 720p quality, auto thumbnail
• **Custom Settings:** Choose range, quality, batch name, etc.

**Reply with:** `default` or `custom`
        """
        
        await self._update_main_message(client, chat_id, settings_text)
        return True
    
    async def handle_range_input(self, client: Client, message: Message):
        """Handle user range input and settings"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session:
            return False
        
        # ✅ FIX: Separate variables for command checks and original text
        user_input_raw = message.text.strip()  # Original case for storage
        user_input_normalized = user_input_raw.lower()  # Lowercase only for command checks
        
        if session.get("step") == "ask_settings":
            if user_input_normalized == "default":  # Command check with lowercase
                # Apply default settings
                session.update({
                    "step": "ask_destination",
                    "selected_range": "1",
                    "batch_name": os.path.splitext(session["txt_filename"])[0],
                    "quality": "720p",
                    "hyperlink_mode": True,
                    "hyperlink_url": "https://t.me/addlist/WLEOw31Nowo4MzY1",
                    "extract_tag": "A Broken Guy 💔🥀",
                    "thumbnail_mode": "auto",
                    "selected_indices": list(range(1, session["total_links"] + 1))
                })
                
                await self._update_main_message(client, chat_id, "✅ **Default Settings Applied**\n\nNow choose where to send files...")
                await self.ask_destination(client, chat_id)
                return True
                
            elif user_input_normalized == "custom":  # Command check with lowercase
                # Start custom settings flow
                session["step"] = "ask_range"
                await self._update_main_message(client, chat_id,
                    "**📍 Custom Range Selection**\n\n"
                    "**Where do you want to start download?**\n\n"
                    "**Format Examples:**\n"
                    "• `1` - Start from 1st link\n" 
                    "• `5` - Skip first 4, start from 5th\n"
                    "• `1-5` - Download only links 1 to 5\n"
                    "• `5-10` - Download only links 5 to 10\n\n"
                    "**Reply with your choice:**"
                )
                return True
        
        elif session.get("step") == "ask_range":
            # Parse range input
            total_links = session["total_links"]
            selected_indices = parse_range_input(user_input_raw, total_links)  # ✅ Use raw input
            
            if not selected_indices:
                await message.reply_text("❌ Invalid range format. Using default (1).")
                selected_indices = [1]
            
            session["selected_range"] = user_input_raw  # ✅ Store original case
            session["selected_indices"] = selected_indices
            session["step"] = "ask_batch_name"
            
            # Ask for batch name
            default_batch = os.path.splitext(session["txt_filename"])[0]
            await self._update_main_message(client, chat_id,
                f"**📁 Batch Name**\n\n"
                f"Default batch name: `{default_batch}`\n\n"
                f"**Reply with:**\n"
                f"• `default` - Use default name\n"
                f"• Your custom batch name"
            )
            return True
        
        elif session.get("step") == "ask_batch_name":
            if user_input_normalized == "default":  # Command check with lowercase
                batch_name = os.path.splitext(session["txt_filename"])[0]
            else:
                batch_name = user_input_raw  # ✅ Store original case
            
            session["batch_name"] = sanitize_filename(batch_name)
            session["step"] = "ask_quality"
            
            # Ask for quality
            await self._update_main_message(client, chat_id,
                "**🎯 Video Quality**\n\n"
                "Choose video quality:\n"
                "• `1080p` - Full HD\n"
                "• `720p` - HD\n" 
                "• `480p` - Standard\n"
                "• `360p` - Medium\n"
                "• `240p` - Low\n"
                "• `144p` - Very Low\n"
                "• `auto` - Best available\n\n"
                "**Reply with your choice:**"
            )
            return True
        
        elif session.get("step") == "ask_quality":
            valid_qualities = ["1080p", "720p", "480p", "360p", "240p", "144p", "auto"]
            if user_input_normalized in valid_qualities:  # Command check with lowercase
                session["quality"] = user_input_normalized  # Quality should be lowercase
            else:
                session["quality"] = "720p"
                await message.reply_text("❌ Invalid quality. Using default (720p).")
            
            session["step"] = "ask_hyperlink"
            
            # Ask for hyperlink mode
            await self._update_main_message(client, chat_id,
                "**🔗 Hyperlink Mode**\n\n"
                "Enable hyperlinks in captions?\n\n"
                "**Reply with:**\n"
                "• `yes` - Enable hyperlinks\n"
                "• `no` - Disable hyperlinks"
            )
            return True
        
        elif session.get("step") == "ask_hyperlink":
            session["hyperlink_mode"] = user_input_normalized == "yes"  # Command check with lowercase
            
            if session["hyperlink_mode"]:
                session["step"] = "ask_hyperlink_url"
                await self._update_main_message(client, chat_id,
                    "**🔗 Hyperlink URL**\n\n"
                    "Enter URL for hyperlink:\n\n"
                    "**Default:** `https://t.me/addlist/WLEOw31Nowo4MzY1`\n\n"
                    "**Reply with:**\n"
                    "• `default` - Use default URL\n"
                    "• Your custom URL"
                )
            else:
                session["step"] = "ask_extract_tag"
                await self._update_main_message(client, chat_id,
                    "**🏷️ Extract Tag**\n\n"
                    "Enter text for 'Extracted By' field:\n\n"
                    "**Default:** `A Broken Guy 💔🥀`\n\n"
                    "**Reply with your text:**"
                )
            return True
        
        elif session.get("step") == "ask_hyperlink_url":
            if user_input_normalized == "default":  # Command check with lowercase
                session["hyperlink_url"] = "https://t.me/addlist/WLEOw31Nowo4MzY1"
            else:
                session["hyperlink_url"] = user_input_raw  # ✅ Store original case
            
            session["step"] = "ask_extract_tag"
            await self._update_main_message(client, chat_id,
                "**🏷️ Extract Tag**\n\n"
                "Enter text for 'Extracted By' field:\n\n"
                "**Default:** `A Broken Guy 💔🥀`\n\n"
                "**Reply with your text:**"
            )
            return True
        
        elif session.get("step") == "ask_extract_tag":
            # ✅ FIX: Keep the original case as sent by user
            if user_input_normalized == "default":  # Command check with lowercase
                session["extract_tag"] = "A Broken Guy 💔🥀"
            else:
                session["extract_tag"] = user_input_raw  # ✅ Store original case
            
            session["step"] = "ask_thumbnail"
            
            # Ask for thumbnail
            await self._update_main_message(client, chat_id,
                "**🖼️ Thumbnail**\n\n"
                "Choose thumbnail option:\n\n"
                "• `auto` - Generate from video (Default)\n"
                "• `no` - No thumbnail\n"
                "• `custom` - Send your own thumbnail\n\n"
                "**Reply with your choice:**"
            )
            return True
        
        elif session.get("step") == "ask_thumbnail":
            if user_input_normalized in ["auto", "no", "custom"]:  # Command check with lowercase
                session["thumbnail_mode"] = user_input_normalized  # Thumbnail mode should be lowercase
                
                if user_input_normalized == "custom":
                    session["step"] = "await_thumbnail"
                    await self._update_main_message(client, chat_id,
                        "**🖼️ Custom Thumbnail**\n\n"
                        "Please send an image (PNG, JPG, JPEG) to use as thumbnail:"
                    )
                else:
                    # AFTER THUMBNAIL SETTING, ASK FOR DESTINATION
                    await self.ask_destination(client, chat_id)
            else:
                await message.reply_text("❌ Invalid choice. Please reply with 'auto', 'no', or 'custom'.")
            return True
        
        elif session.get("step") == "await_thumbnail":
            # Handle thumbnail image - support PNG, JPG, JPEG
            if message.photo or (message.document and 
                               message.document.mime_type and 
                               message.document.mime_type.startswith('image/')):
                # Download the thumbnail
                thumb_path = os.path.join(TEMP_DIR, f"custom_thumb_{chat_id}.jpg")
                await message.download(file_name=thumb_path)
                
                # Convert to JPG if needed
                try:
                    with Image.open(thumb_path) as img:
                        if img.format != 'JPEG':
                            rgb_img = img.convert('RGB')
                            rgb_img.save(thumb_path, 'JPEG', quality=85)
                            print(f"✅ Converted thumbnail to JPG format")
                except Exception as e:
                    print(f"Thumbnail conversion error: {e}")
                
                session["custom_thumbnail"] = thumb_path
                
                # Send confirmation message
                await message.reply_text("✅ **Custom thumbnail received successfully!**")
                
                # AFTER THUMBNAIL SETTING, ASK FOR DESTINATION
                await self.ask_destination(client, chat_id)
                return True
            else:
                await message.reply_text("❌ Please send an image (PNG, JPG, JPEG) as thumbnail.")
                return True
        
        return False

    # DESTINATION HANDLING METHODS
    async def ask_destination(self, client: Client, chat_id: int):
        """Ask user for destination (current chat or groups/channels)"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if not session:
            return
        
        session["step"] = "ask_destination"
        
        destination_text = """
📤 **Choose Download Destination**

Where would you like to send the downloaded files?

**Options:**
• `here` - Send files to this chat (current)
• `group` - Send to specific group/channel
• `multiple` - Send to multiple destinations
• `d` - Default (send here)

**Format for group/channel:**
`-1001234567890` (with -100 prefix)
`@channel_username`

**For multiple destinations:**
`-1001234567890, -1009876543210, @channel1, @channel2`

**Reply with your choice:**
        """
        
        await self._update_main_message(client, chat_id, destination_text)

    async def handle_destination_input(self, client: Client, message: Message):
        """Handle destination input"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "ask_destination":
            return False
        
        user_input = message.text.strip().lower()
        
        if user_input in ['here', 'd', 'default']:
            # Send to current chat
            session["destinations"] = [chat_id]
            session["step"] = "confirm_settings"
            await self.show_settings_confirmation(client, chat_id)
            return True
        
        elif user_input == 'group':
            session["step"] = "ask_single_destination"
            await self._update_main_message(client, chat_id,
                "📤 **Single Group/Channel Destination**\n\n"
                "Send the group/channel ID or username:\n\n"
                "**Examples:**\n"
                "• `-1001234567890` (with -100 prefix)\n"
                "• `@my_channel`\n"
                "• `@username`\n\n"
                "**Reply with the destination:**"
            )
            return True
        
        elif user_input == 'multiple':
            session["step"] = "ask_multiple_destinations"
            await self._update_main_message(client, chat_id,
                "📤 **Multiple Destinations**\n\n"
                "Send multiple group/channel IDs or usernames separated by commas:\n\n"
                "**Examples:**\n"
                "• `-1001234567890, -1009876543210`\n"
                "• `@channel1, @channel2, @backup_channel`\n"
                "• `-1001234567890, @my_channel, -1009876543210`\n\n"
                "**Reply with destinations (comma separated):**"
            )
            return True
        
        # If user directly sent destination IDs
        elif any(prefix in user_input for prefix in ['-100', '@']):
            session["step"] = "ask_destination_confirm"
            session["pending_destinations"] = user_input
            await self._process_destination_input(client, chat_id, user_input, is_confirmation=False)
            return True
        
        return False

    async def handle_single_destination(self, client: Client, message: Message):
        """Handle single destination input"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "ask_single_destination":
            return False
        
        destination = message.text.strip()
        session["step"] = "ask_destination_confirm"
        session["pending_destinations"] = destination
        await self._process_destination_input(client, chat_id, destination, is_confirmation=False)
        return True

    async def handle_multiple_destinations(self, client: Client, message: Message):
        """Handle multiple destinations input"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "ask_multiple_destinations":
            return False
        
        destinations = message.text.strip()
        session["step"] = "ask_destination_confirm"
        session["pending_destinations"] = destinations
        await self._process_destination_input(client, chat_id, destinations, is_confirmation=False)
        return True

    async def _process_destination_input(self, client: Client, chat_id: int, destinations_input: str, is_confirmation: bool = False):
        """Process destination input and show confirmation"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if not session:
            return
        
        # Parse destinations
        destinations = []
        invalid_destinations = []
        
        for dest in destinations_input.split(','):
            dest = dest.strip()
            if dest:
                # Validate destination format
                if dest.startswith('-100') and dest[4:].isdigit():
                    destinations.append(int(dest))
                elif dest.startswith('@'):
                    destinations.append(dest)
                else:
                    invalid_destinations.append(dest)
        
        if not destinations and not is_confirmation:
            await self._update_main_message(client, chat_id,
                "❌ **Invalid destinations!**\n\n"
                "Please provide valid group/channel IDs or usernames.\n\n"
                "**Valid formats:**\n"
                "• `-1001234567890` (with -100 prefix)\n"
                "• `@channel_username`\n\n"
                "**Try again:**"
            )
            return
        
        if invalid_destinations and not is_confirmation:
            invalid_text = "\n".join([f"• `{dest}`" for dest in invalid_destinations])
            await self._update_main_message(client, chat_id,
                f"⚠️ **Some destinations are invalid:**\n\n{invalid_text}\n\n"
                f"✅ **Valid destinations found:** {len(destinations)}\n\n"
                "**Reply with:** `confirm` to proceed with valid destinations only\n"
                "**Or:** `cancel` to start over"
            )
            session["step"] = "confirm_destinations"
            session["valid_destinations"] = destinations
            return
        
        if not is_confirmation:
            session["valid_destinations"] = destinations
        
        # Show confirmation
        dest_text = "\n".join([f"• `{dest}`" for dest in (destinations if not is_confirmation else session.get("valid_destinations", []))])
        await self._update_main_message(client, chat_id,
            f"📋 **Destination Confirmation**\n\n"
            f"**Files will be sent to:**\n{dest_text}\n\n"
            f"**Reply with:** `confirm` to start download\n"
            f"**Or:** `cancel` to start over"
        )
        session["step"] = "confirm_destinations"

    async def handle_destination_confirmation(self, client: Client, message: Message):
        """Handle destination confirmation"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "confirm_destinations":
            return False
        
        user_input = message.text.strip().lower()
        
        if user_input == 'confirm':
            session["destinations"] = session.get("valid_destinations", [])
            session["step"] = "confirm_settings"
            await self.show_settings_confirmation(client, chat_id)
            return True
        elif user_input == 'cancel':
            await self._update_main_message(client, chat_id, "❌ **Operation cancelled.**\n\nUse /txt to start over.")
            DOWNLOAD_SESSIONS.pop(chat_id, None)
            return True
        
        return False

    async def show_settings_confirmation(self, client: Client, chat_id: int):
        """Show settings confirmation before starting download"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if not session:
            return
        
        settings_text = f"""
✅ **Settings Confirmation**

📁 **Batch Name:** `{session['batch_name']}`
📍 **Range:** `{session['selected_range']}`
🎯 **Quality:** `{session['quality']}`
🔗 **Hyperlink Mode:** `{'Yes' if session['hyperlink_mode'] else 'No'}`
🏷️ **Extract Tag:** `{session['extract_tag']}`
🖼️ **Thumbnail:** `{session['thumbnail_mode']}`

**Total Links to Process:** `{len(session['selected_indices'])}`

**Reply with:** `start` to begin download or `cancel` to cancel.
        """
        
        await self._update_main_message(client, chat_id, settings_text)
    
    async def handle_message_confirmation(self, client: Client, message: Message):
        """Handle start/cancel confirmation"""
        chat_id = message.chat.id
        session = DOWNLOAD_SESSIONS.get(chat_id)
        
        if not session or session.get("step") != "confirm_settings":
            return False
        
        user_input = message.text.strip().lower()
        
        if user_input == "start":
            # Send and pin the settings confirmation message to ALL DESTINATIONS
            settings_text = f"""
✅ **Download Started!**

📁 **Batch Name:** `{session['batch_name']}`
📍 **Range:** `{session['selected_range']}`
🎯 **Quality:** `{session['quality']}`
🔗 **Hyperlink Mode:** `{'Yes' if session['hyperlink_mode'] else 'No'}`
🏷️ **Extract Tag:** `{session['extract_tag']}`
🖼️ **Thumbnail:** `{session['thumbnail_mode']}`

**Total Links to Process:** `{len(session['selected_indices'])}`

🚀 **Download in progress...**
            """
            
            # Send to all destinations and pin
            for destination in session["destinations"]:
                try:
                    start_msg = await client.send_message(destination, settings_text, parse_mode=ParseMode.MARKDOWN)
                    try:
                        await start_msg.pin(disable_notification=True)
                    except Exception as e:
                        print(f"Could not pin message in {destination}: {e}")
                except Exception as e:
                    print(f"Failed to send start message to {destination}: {e}")
            
            session["step"] = "downloading"
            await self.process_download_batch(client, chat_id)
            return True
        elif user_input == "cancel":
            await self._update_main_message(client, chat_id, "❌ Download cancelled.")
            self.cleanup_session(chat_id)
            return True
        
        return False
    
    def cleanup_session(self, chat_id: int):
        """Clean up download session"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if session:
            if "txt_path" in session and os.path.exists(session["txt_path"]):
                os.remove(session["txt_path"])
            if "custom_thumbnail" in session and os.path.exists(session["custom_thumbnail"]):
                os.remove(session["custom_thumbnail"])
        DOWNLOAD_SESSIONS.pop(chat_id, None)
    
    async def process_download_batch(self, client: Client, chat_id: int):
        """Process the download batch with proper link type detection - FIXED FOR MULTIPLE PDFs"""
        session = DOWNLOAD_SESSIONS.get(chat_id)
        if not session:
            return
        
        # Get selected entries based on range
        all_entries = session.get("all_entries", [])
        selected_indices = session.get("selected_indices", [])
        selected_entries = [all_entries[i-1] for i in selected_indices if 1 <= i <= len(all_entries)]
        
        if not selected_entries:
            await self._update_main_message(client, chat_id, "❌ No entries found in the specified range.")
            self.cleanup_session(chat_id)
            return
        
        batch_name = session.get("batch_name", "download_batch")
        quality_pref = session.get("quality", "720p")
        extract_tag = session.get("extract_tag", "A Broken Guy 💔🥀")  # Original case preserved
        hyperlink_mode = session.get("hyperlink_mode", False)
        hyperlink_url = session.get("hyperlink_url", "https://t.me/addlist/WLEOw31Nowo4MzY1")
        thumbnail_mode = session.get("thumbnail_mode", "auto")
        custom_thumbnail = session.get("custom_thumbnail")
        selected_range = session.get("selected_range", "1")
        session_id = session.get("session_id", "default")
        
        # Get destinations (default to current chat if not set)
        destinations = session.get("destinations", [chat_id])
        
        successful_downloads = 0
        failed_downloads = 0
        skipped_duplicates = 0
        file_counter = 1  # Start from 1, increment ONLY for successfully uploaded files
        
        async def send_to_destinations(file_path: str, caption: str, is_video: bool = False, duration: int = 0, thumbnail: str = None):
            """Send file to all destinations"""
            results = []
            for dest in destinations:
                try:
                    if is_video:
                        sent_msg = await client.send_video(
                            dest,
                            file_path,
                            caption=caption,
                            duration=duration,
                            thumb=thumbnail,
                            supports_streaming=True,
                            parse_mode=ParseMode.MARKDOWN
                        )
                    else:
                        sent_msg = await client.send_document(
                            dest,
                            file_path,
                            caption=caption,
                            parse_mode=ParseMode.MARKDOWN
                        )
                    results.append((dest, True, sent_msg.id))
                except Exception as e:
                    print(f"❌ Failed to send to {dest}: {e}")
                    results.append((dest, False, str(e)))
            return results
        
        async with aiohttp.ClientSession() as http_session:
            for index, (txt_title, txt_url) in enumerate(selected_entries, 1):
                # Detect link type from TXT URL
                link_type = detect_link_type_from_txt(txt_url)
                
                # Update main progress message
                await self._update_main_progress(
                    client, chat_id, batch_name, index, len(selected_entries), txt_title,
                    f"Detected: {link_type.upper()}", successful_downloads, failed_downloads,
                    skipped_duplicates, selected_range, file_counter, len(destinations)
                )
                
                json_fetch_failed = False
                try:
                    # Fetch JSON from the TXT URL
                    print(f"🔗 Fetching JSON from: {txt_url}")
                    async with http_session.get(txt_url, timeout=30) as response:
                        if response.status == 200:
                            json_data = await response.json()
                            all_json_links = extract_links_from_json(json_data)
                            print(f"✅ Found {len(all_json_links)} total links in JSON")
                        else:
                            all_json_links = []
                            print(f"❌ HTTP {response.status} for: {txt_url}")
                            json_fetch_failed = True
                except Exception as e:
                    print(f"❌ Error fetching JSON from {txt_url}: {e}")
                    all_json_links = []
                    json_fetch_failed = True
                
                # Only count as failed if JSON fetch actually failed
                if json_fetch_failed:
                    failed_downloads += 1
                    # DON'T increment file_counter for failed JSON fetch
                    continue
                
                if not all_json_links:
                    print(f"⏭️ No links found in JSON response for: {txt_title}")
                    failed_downloads += 1
                    # DON'T increment file_counter for empty JSON response
                    continue
                
                # Filter links based on detected type
                if link_type == "video":
                    filtered_links = [link for link in all_json_links if link.get('type') == 'video']
                    print(f"🎥 Filtered to {len(filtered_links)} video links")
                elif link_type == "pdf":
                    filtered_links = [link for link in all_json_links if link.get('type') == 'pdf']
                    print(f"📄 Filtered to {len(filtered_links)} PDF links")
                else:
                    # If unknown type, use all links
                    filtered_links = all_json_links
                    print(f"❓ Using all {len(filtered_links)} links (unknown type)")
                
                if not filtered_links:
                    print(f"⏭️ No {link_type} links found for: {txt_title}")
                    failed_downloads += 1
                    # DON'T increment file_counter for no filtered links
                    continue
                
                # Create entry folder
                entry_folder = os.path.join(DOWNLOADS_DIR, sanitize_filename(batch_name), sanitize_filename(txt_title))
                os.makedirs(entry_folder, exist_ok=True)
                
                # Process based on link type - FIXED: Process ALL PDFs, not just first one
                if link_type == "pdf":
                    # Download ALL PDFs found in JSON response
                    pdf_downloaded_in_this_entry = 0
                    for pdf_index, pdf in enumerate(filtered_links, 1):
                        try:
                            pdf_url = pdf.get('url')
                            if not pdf_url:
                                print(f"❌ No PDF URL in JSON response for PDF {pdf_index}")
                                continue
                            
                            # Check for duplicate PDF
                            pdf_hash = create_file_hash(pdf_url, f"pdf_{pdf_index}")
                            if is_already_downloaded(pdf_hash, session_id):
                                print(f"⏭️ PDF {pdf_index} already downloaded: {txt_title}")
                                skipped_duplicates += 1
                                # DON'T increment file_counter for skipped duplicates
                                continue
                            
                            # Use title from JSON for PDF, add PDF number if multiple
                            pdf_title = pdf.get('title', txt_title)
                            if len(filtered_links) > 1:
                                pdf_title = f"{pdf_title}"
                            
                            # Use current file_counter for this PDF
                            current_file_id = str(file_counter).zfill(3)
                            pdf_filename = f"{current_file_id}_{sanitize_filename(pdf_title)}.pdf"
                            pdf_path = os.path.join(entry_folder, pdf_filename)
                            
                            # Update progress for PDF download
                            await self._update_main_progress(
                                client, chat_id, batch_name, index, len(selected_entries), txt_title,
                                f"Downloading PDF {pdf_index}/{len(filtered_links)}...", 
                                successful_downloads, failed_downloads,
                                skipped_duplicates, selected_range, file_counter, len(destinations)
                            )
                            
                            print(f"📥 Downloading PDF {pdf_index}: {pdf_title}")
                            downloaded_path = await stream_download(
                                http_session, pdf_url, pdf_path,
                                progress_cb=lambda d, t, s, e: self._update_download_progress(
                                    client, chat_id, batch_name, index, len(selected_entries), txt_title,
                                    f"PDF {pdf_index}", d, t, s, e, successful_downloads, failed_downloads, 
                                    skipped_duplicates, selected_range, file_counter, len(destinations)
                                )
                            )
                            
                            if downloaded_path and os.path.exists(downloaded_path):
                                # Mark as downloaded
                                mark_as_downloaded(pdf_hash, session_id)
                                
                                # Upload PDF to all destinations
                                caption = self._create_caption(pdf_title, f"PDF {pdf_index}", extract_tag, batch_name, current_file_id, hyperlink_mode, hyperlink_url)
                                print(f"📤 Uploading PDF {pdf_index}: {downloaded_path} to {len(destinations)} destinations")
                                
                                file_size = os.path.getsize(downloaded_path)
                                if file_size > 0:
                                    upload_results = await send_to_destinations(downloaded_path, caption, is_video=False)
                                    
                                    # Log upload results
                                    successful_uploads = 0
                                    for dest, success, msg_id_or_error in upload_results:
                                        if success:
                                            successful_uploads += 1
                                            print(f"✅ PDF {pdf_index} sent to {dest} (Message ID: {msg_id_or_error})")
                                        else:
                                            print(f"❌ Failed to send PDF {pdf_index} to {dest}: {msg_id_or_error}")
                                    
                                    if successful_uploads > 0:
                                        successful_downloads += 1
                                        pdf_downloaded_in_this_entry += 1
                                        file_counter += 1  # Increment file counter ONLY for successful upload
                                        print(f"✅ PDF {pdf_index} uploaded successfully: {pdf_title} (File ID: {current_file_id}) to {successful_uploads} destinations")
                                    else:
                                        print(f"❌ PDF {pdf_index} failed to upload to any destination: {pdf_title}")
                                        failed_downloads += 1
                                        # DON'T increment file_counter for failed upload
                                else:
                                    print(f"❌ PDF {pdf_index} file is empty: {downloaded_path}")
                                    failed_downloads += 1
                                    # DON'T increment file_counter for failed upload
                            else:
                                print(f"❌ PDF {pdf_index} download failed: {pdf_title}")
                                failed_downloads += 1
                                # DON'T increment file_counter for failed download
                            
                        except Exception as e:
                            print(f"❌ PDF {pdf_index} download/upload error: {e}")
                            failed_downloads += 1
                            # DON'T increment file_counter for errors
                    
                    # If no PDFs were downloaded in this entry, don't increment file counter
                    # file_counter remains same for next entry
                
                elif link_type == "video":
                    # Select best quality video (only one video per entry)
                    selected_video = select_best_quality(filtered_links, quality_pref)
                    if selected_video:
                        try:
                            video_url = selected_video.get('url')
                            video_quality = selected_video.get('quality', 'Unknown')
                            video_title = selected_video.get('title', txt_title)
                            
                            if not video_url:
                                print(f"❌ No video URL in JSON response")
                                # DON'T increment file_counter for no video URL
                                continue
                            
                            # Check for duplicate video with same quality
                            video_hash = create_file_hash(video_url, video_quality)
                            if is_already_downloaded(video_hash, session_id):
                                print(f"⏭️ Skipping duplicate video: {video_title} ({video_quality})")
                                skipped_duplicates += 1
                                # DON'T increment file_counter for skipped duplicates
                                continue
                            
                            # Use current file_counter for this video
                            current_file_id = str(file_counter).zfill(3)
                            video_filename = f"{current_file_id}_{sanitize_filename(video_title)}.mp4"
                            video_path = os.path.join(entry_folder, video_filename)
                            
                            # Update progress for video download
                            await self._update_main_progress(
                                client, chat_id, batch_name, index, len(selected_entries), txt_title,
                                f"Downloading video ({video_quality})",
                                successful_downloads, failed_downloads,
                                skipped_duplicates, selected_range, file_counter, len(destinations)
                            )
                            
                            print(f"🎥 Downloading video: {video_title} ({video_quality})")
                            
                            if "m3u8" in video_url.lower():
                                downloaded_path = await ffmpeg_hls_to_mp4(
                                    video_url, video_path,
                                    progress_cb=lambda d, t, s, e: self._update_download_progress(
                                        client, chat_id, batch_name, index, len(selected_entries), txt_title,
                                        f"Video ({video_quality})", None, None, None, e, successful_downloads,
                                        failed_downloads, skipped_duplicates, selected_range, file_counter, len(destinations)
                                    )
                                )
                            else:
                                downloaded_path = await stream_download(
                                    http_session, video_url, video_path,
                                    progress_cb=lambda d, t, s, e: self._update_download_progress(
                                        client, chat_id, batch_name, index, len(selected_entries), txt_title,
                                        f"Video ({video_quality})", d, t, s, e, successful_downloads,
                                        failed_downloads, skipped_duplicates, selected_range, file_counter, len(destinations)
                                    )
                                )
                            
                            if downloaded_path and os.path.exists(downloaded_path):
                                # Mark as downloaded
                                mark_as_downloaded(video_hash, session_id)
                                
                                # Get video duration
                                duration = await get_video_duration(downloaded_path)
                                
                                # Handle thumbnail
                                thumbnail_path = None
                                if thumbnail_mode == "auto":
                                    thumb_path = os.path.join(TEMP_DIR, f"thumb_{int(time.time())}.jpg")
                                    if await generate_video_thumbnail(downloaded_path, thumb_path):
                                        thumbnail_path = thumb_path
                                        print(f"✅ Auto thumbnail generated: {thumbnail_path}")
                                elif thumbnail_mode == "custom" and custom_thumbnail:
                                    thumbnail_path = custom_thumbnail
                                    print(f"✅ Using custom thumbnail: {thumbnail_path}")
                                
                                # Upload video to all destinations
                                caption = self._create_caption(video_title, f"Video ({video_quality})", extract_tag, batch_name, current_file_id, hyperlink_mode, hyperlink_url)
                                print(f"📤 Uploading video: {downloaded_path} to {len(destinations)} destinations")
                                
                                file_size = os.path.getsize(downloaded_path)
                                if file_size > 0:
                                    upload_results = await send_to_destinations(downloaded_path, caption, is_video=True, duration=duration, thumbnail=thumbnail_path)
                                    
                                    # Cleanup auto-generated thumbnail
                                    if thumbnail_mode == "auto" and thumbnail_path and os.path.exists(thumbnail_path):
                                        os.remove(thumbnail_path)
                                    
                                    # Log upload results
                                    successful_uploads = 0
                                    for dest, success, msg_id_or_error in upload_results:
                                        if success:
                                            successful_uploads += 1
                                            print(f"✅ Video sent to {dest} (Message ID: {msg_id_or_error})")
                                        else:
                                            print(f"❌ Failed to send video to {dest}: {msg_id_or_error}")
                                    
                                    if successful_uploads > 0:
                                        successful_downloads += 1
                                        file_counter += 1  # Increment file counter ONLY for successful upload
                                        print(f"✅ Video uploaded successfully: {video_title} (File ID: {current_file_id}) to {successful_uploads} destinations")
                                    else:
                                        print(f"❌ Video failed to upload to any destination: {video_title}")
                                        failed_downloads += 1
                                        # DON'T increment file_counter for failed upload
                                else:
                                    print(f"❌ Video file is empty: {downloaded_path}")
                                    failed_downloads += 1
                                    # DON'T increment file_counter for failed upload
                            else:
                                print(f"❌ Video download failed: {video_title}")
                                failed_downloads += 1
                                # DON'T increment file_counter for failed download
                            
                        except Exception as e:
                            print(f"❌ Video download/upload error: {e}")
                            failed_downloads += 1
                            # DON'T increment file_counter for errors
        
        # Send final status message as a NEW message to ALL DESTINATIONS and pin it
        destinations_info = ""
        for i, dest in enumerate(destinations, 1):
            destinations_info += f"   • `{dest}`\n"

        final_text = (
            f"✅ **Download Complete!**\n\n"
            f"📁 **Batch:** `{batch_name}`\n"
            f"📍 **Range:** `{selected_range}`\n"
            f"📤 **Destinations:** `{len(destinations)}`\n"
            f"{destinations_info}\n"
            f"📊 **Results:**\n"
            f"   • ✅ Successful: `{successful_downloads}`\n"
            f"   • ❌ Failed: `{failed_downloads}`\n"
            f"   • ⏭️ Skipped: `{skipped_duplicates}`\n\n"
            f"🏷️ **Extracted By:** [{extract_tag}]({hyperlink_url})"
        )
        
        # Send final status to all destinations and pin
        for destination in destinations:
            try:
                final_msg = await client.send_message(destination, final_text, parse_mode=ParseMode.MARKDOWN)
                # Pin the final status message
                try:
                    await final_msg.pin(disable_notification=True)
                except Exception as e:
                    print(f"Could not pin final message in {destination}: {e}")
            except Exception as e:
                print(f"❌ Failed to send final message to {destination}: {e}")
        
        # Cleanup
        self.cleanup_session(chat_id)
    
    async def _update_main_progress(self, client: Client, chat_id: int, batch_name: str, current: int, total: int,
                                    title: str, status: str, success: int, failed: int, 
                                    skipped: int, selected_range: str, file_counter: int, destination_count: int):
        """Update main progress message"""
        progress_percent = (current / total) * 100
        progress_bar = "█" * int(progress_percent / 5) + "░" * (20 - int(progress_percent / 5))
        
        progress_text = (
            f"📁 **Batch:** `{batch_name}`\n"
            f"📍 **Range:** `{selected_range}`\n"
            f"📤 **Destinations:** `{destination_count}`\n"
            f"📊 **File ID:** `{str(file_counter).zfill(3)}`\n\n"
            f"📦 **Progress:** `{current}/{total}`\n"
            f"`{progress_bar}` `{progress_percent:.1f}%`\n\n"
            f"📝 **Current:** `{title[:50]}{'...' if len(title) > 50 else ''}`\n"
            f"🔄 **Status:** `{status}`\n\n"
            f"📈 **Results:** ✅ `{success}` | ❌ `{failed}` | ⏭️ `{skipped}`"
        )
        
        await self._update_main_message(client, chat_id, progress_text)
    
    async def _update_download_progress(self, client: Client, chat_id: int, 
                                      batch_name: str, current: int, total: int,
                                      title: str, file_type: str, downloaded: int, 
                                      total_size: int, speed: float, elapsed: float,
                                      success: int, failed: int, skipped: int,
                                      selected_range: str, file_counter: int, destination_count: int):
        """Update download progress with speed and size"""
        if downloaded is None or total_size is None:
            # HLS conversion progress
            status = f"{file_type} - Converting... ({elapsed:.0f}s)"
        else:
            # Download progress with speed and size
            if total_size > 0:
                percent = (downloaded / total_size) * 100
                speed_mb = speed / (1024 * 1024)
                downloaded_mb = downloaded / (1024 * 1024)
                total_mb = total_size / (1024 * 1024)
                status = f"{file_type} - {percent:.1f}% ({downloaded_mb:.1f}/{total_mb:.1f} MB) - {speed_mb:.1f} MB/s"
            else:
                downloaded_mb = downloaded / (1024 * 1024)
                status = f"{file_type} - {downloaded_mb:.1f} MB"
        
        progress_text = self._create_progress_text(
            batch_name, current, total, title, status, success, failed, 
            skipped, selected_range, file_counter, destination_count
        )
        
        await self._update_main_message(client, chat_id, progress_text)
    
    def _create_progress_text(self, batch_name: str, current: int, total: int, 
                            title: str, status: str, success: int, failed: int, 
                            skipped: int, selected_range: str, file_counter: int, destination_count: int):
        """Create progress text with file ID"""
        progress_percent = (current / total) * 100
        progress_bar = "█" * int(progress_percent / 5) + "░" * (20 - int(progress_percent / 5))
        
        return (
            f"📁 **Batch:** `{batch_name}`\n"
            f"📍 **Range:** `{selected_range}`\n"
            f"📤 **Destinations:** `{destination_count}`\n"
            f"📊 **File ID:** `{str(file_counter).zfill(3)}`\n\n"
            f"📦 **Progress:** `{current}/{total}`\n"
            f"`{progress_bar}` `{progress_percent:.1f}%`\n\n"
            f"📝 **Current:** `{title[:50]}{'...' if len(title) > 50 else ''}`\n"
            f"🔄 **Status:** `{status}`\n\n"
            f"📈 **Results:** ✅ `{success}` | ❌ `{failed}` | ⏭️ `{skipped}`"
        )
    
    def _create_caption(self, title: str, file_type: str, extract_tag: str, 
                       batch_name: str, file_id: str, hyperlink_mode: bool, hyperlink_url: str = None):
        """Create caption with proper formatting"""
        if hyperlink_mode and hyperlink_url:
            return (
                f"**{title}**\n\n"
                f"📁 **Type:** `{file_type}`\n"
                f"🏷️ **File ID:** `{file_id}`\n"
                f"📦 **Batch:** `{batch_name}`\n\n"
                f"🔗 **Extracted By:** [{extract_tag}]({hyperlink_url})"
            )
        else:
            return (
                f"**{title}**\n\n"
                f"📁 **Type:** `{file_type}`\n"
                f"🏷️ **File ID:** `{file_id}`\n"
                f"📦 **Batch:** `{batch_name}`\n\n"
                f"🏷️ **Extracted By:** {extract_tag}"
            )
    
    async def handle_callback(self, client: Client, callback_query):
        """Handle download-related callbacks - kept for compatibility"""
        await callback_query.answer("Please use text commands for configuration")
        return False

# Global download manager instance
download_manager = None

def setup_download_manager(app: Client):
    """Initialize download manager"""
    global download_manager
    download_manager = DownloadManager(app)
    return download_manager