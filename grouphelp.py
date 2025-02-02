import asyncio
import re
from pyrogram import Client, filters
from pyrogram.types import Message, ChatPermissions

# 🎯 Bot Credentials
API_ID = "25773625"  # Your API ID here
API_HASH = "137dc2742789fc81191a9bf7a25ff922"  # Your API Hash here
BOT_TOKEN = "7735038238:AAHs67olH_Ui5Txa3CQlNisUQffyLVlZs1M"  # Your Bot Token here

bot = Client("AdvancedGroupHelper", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# 🛡️ Admin ID (Only this user can run the /dltlinks command)
ADMIN_ID = 5548106944  # Use your Admin ID here

# 🛡️ Sudo Users (Super Admins)
SUDO_USERS = [5548106944]

# 🔗 Allowed & Banned Domains
ALLOWED_DOMAINS, BANNED_DOMAINS = [], []
warns = {}

# 📌 **Check if User is Admin**
async def is_admin(chat_id, user_id):
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        return member.status in ["administrator", "creator"]
    except:
        return False

# 🎯 **Set Allowed Links**
@bot.on_message(filters.command("allowlinks") & filters.user(SUDO_USERS))
async def allow_links(_, message: Message):
    global ALLOWED_DOMAINS
    domains = message.text.split()[1:]
    
    if not domains:
        return await message.reply("❌ **Usage:** `/allowlinks youtube.com t.me`")

    ALLOWED_DOMAINS = domains
    await message.reply(f"✅ **Allowed Links Updated:** {', '.join(ALLOWED_DOMAINS)}")

# 🎯 **Set Banned Links**
@bot.on_message(filters.command("banlinks") & filters.user(SUDO_USERS))
async def ban_links(_, message: Message):
    global BANNED_DOMAINS
    domains = message.text.split()[1:]
    
    if not domains:
        return await message.reply("❌ **Usage:** `/banlinks facebook.com tiktok.com`")

    BANNED_DOMAINS = domains
    await message.reply(f"🚫 **Banned Links Updated:** {', '.join(BANNED_DOMAINS)}")

# 📌 **Show Link Settings**
@bot.on_message(filters.command("linksettings") & filters.user(SUDO_USERS))
async def show_link_settings(_, message: Message):
    allowed = ", ".join(ALLOWED_DOMAINS) if ALLOWED_DOMAINS else "❌ No Allowed Links Set"
    banned = ", ".join(BANNED_DOMAINS) if BANNED_DOMAINS else "❌ No Banned Links Set"
    
    await message.reply(f"**🔗 Link Settings:**\n✅ **Allowed Links:** {allowed}\n🚫 **Banned Links:** {banned}")

# 🚨 **Auto-Moderate Links**
@bot.on_message(filters.text & filters.group)
async def link_filter(_, message: Message):
    if await is_admin(message.chat.id, message.from_user.id):
        return  # ✅ Admins Are Exempt from Link Moderation

    url_pattern = r"(https?://[^\s]+)"
    links_found = re.findall(url_pattern, message.text)

    if links_found:
        for link in links_found:
            domain = link.split("/")[2]

            # 🚫 Delete Banned Links
            if domain in BANNED_DOMAINS:
                await message.delete()
                warns[message.from_user.id] = warns.get(message.from_user.id, 0) + 1
                warn_count = warns[message.from_user.id]

                if warn_count >= 3:
                    await bot.ban_chat_member(message.chat.id, message.from_user.id)
                    await message.reply(f"🚨 {message.from_user.mention} **banned for posting restricted links!**")
                else:
                    await message.reply(f"⚠️ {message.from_user.mention}, **Warning {warn_count}/3** – Banned links are not allowed!")
                return

            # ❌ Block Unapproved Links
            if ALLOWED_DOMAINS and domain not in ALLOWED_DOMAINS:
                await message.delete()
                await message.reply(f"🚫 {message.from_user.mention}, **Only approved links are allowed!**")
                return

# 🔇 **Mute User**
@bot.on_message(filters.command("mute") & filters.user(SUDO_USERS))
async def mute_user(_, message: Message):
    if not message.reply_to_message:
        return await message.reply("❌ **Reply to a user to mute them!**")

    user_id = message.reply_to_message.from_user.id
    await bot.restrict_chat_member(message.chat.id, user_id, ChatPermissions())
    await message.reply(f"🔇 {message.reply_to_message.from_user.mention} **has been muted!**")

# 🔊 **Unmute User**
@bot.on_message(filters.command("unmute") & filters.user(SUDO_USERS))
async def unmute_user(_, message: Message):
    if not message.reply_to_message:
        return await message.reply("❌ **Reply to a user to unmute them!**")

    user_id = message.reply_to_message.from_user.id
    await bot.restrict_chat_member(message.chat.id, user_id, ChatPermissions(can_send_messages=True))
    await message.reply(f"🔊 {message.reply_to_message.from_user.mention} **has been unmuted!**")

# 🔥 **Ban User**
@bot.on_message(filters.command("ban") & filters.user(SUDO_USERS))
async def ban_user(_, message: Message):
    if not message.reply_to_message:
        return await message.reply("❌ **Reply to a user to ban them!**")

    user_id = message.reply_to_message.from_user.id
    await bot.ban_chat_member(message.chat.id, user_id)
    await message.reply(f"🚨 {message.reply_to_message.from_user.mention} **has been banned!**")

# ✅ **Unban User**
@bot.on_message(filters.command("unban") & filters.user(SUDO_USERS))
async def unban_user(_, message: Message):
    if len(message.command) < 2:
        return await message.reply("❌ **Usage:** `/unban user_id`")

    user_id = int(message.command[1])
    await bot.unban_chat_member(message.chat.id, user_id)
    await message.reply(f"✅ **User {user_id} has been unbanned!**")

# 🏅 **Check Admin Status**
@bot.on_message(filters.command("isadmin") & filters.user(SUDO_USERS))
async def check_admin(_, message: Message):
    is_admin_status = await is_admin(message.chat.id, message.from_user.id)

    await message.reply(
        f"👤 **Admin Status:**\n"
        f"📌 **Group Admin:** {'✅ Yes' if is_admin_status else '❌ No'}"
    )

# 📌 **Show All Available Commands**
@bot.on_message(filters.command("showcommands"))
async def show_commands(_, message: Message):
    commands_list = """
🔹 **Group Helper Bot Commands** 🔹

🔗 **Link Moderation:**
/allowlinks [domains] - Set allowed links
/banlinks [domains] - Set banned links
/linksettings - Show current link settings

⚠ **Auto-Moderation:**
🚫 Auto-delete banned links
❌ Block unapproved links
⚠ 3 warnings = Auto-ban

🔧 **Admin Controls:**
/mute - Mute a user
/unmute - Unmute a user
/ban - Ban a user
/unban [user_id] - Unban a user
/isadmin - Check admin status

🔍 **Utility:**
/showcommands - Show all commands
    """
    await message.reply(commands_list)

# 📌 **Delete Telegram Links from All Groups & Channels (Only for ADMIN_ID)**
@bot.on_message(filters.command("dltlinks"))
async def delete_links(_, message: Message):
    if message.from_user.id != ADMIN_ID:
        return await message.reply("❌ **You are not authorized to run this command!**")
    
    deleted_count = 0
    failed_groups = []
    
    async for dialog in bot.iter_dialogs():
        chat_id = dialog.chat.id

        try:
            # Check if bot is admin in this group/channel
            chat_member = await bot.get_chat_member(chat_id, "me")
            if chat_member.status not in ["administrator", "creator"]:
                continue  # Skip if bot is not an admin

            async for msg in bot.search_messages(chat_id, query="t.me"):
                await bot.delete_messages(chat_id, msg.message_id)
                deleted_count += 1

        except Exception as e:
            failed_groups.append(chat_id)
    
    success_msg = f"✅ **Deleted {deleted_count} Telegram links from all admin groups & channels!**"
    fail_msg = f"⚠ **Failed to scan {len(failed_groups)} groups/channels.**" if failed_groups else ""

    await message.reply(success_msg + ("\n" + fail_msg if fail_msg else ""))
