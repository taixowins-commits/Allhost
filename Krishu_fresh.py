#!/usr/bin/env python3
# EREN BOT - ULTIMATE with /slide <base> and auto-promote

import asyncio
import json
import os
import random
import time
from telegram import Update, ChatMemberAdministrator
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, ChatMemberHandler
from telegram.error import BadRequest, Forbidden
import logging
from pathlib import Path

# ==================== MINIMAL LOGGING ====================
logging.basicConfig(level=logging.WARNING, format='%(message)s')
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

# ==================== CONFIG ====================
TOKENS = [
"8720586235:AAE5xgCfwpuRsacmMnXFVLQwYPNe3WZb-Pw", 
"8792730694:AAEhTcAN9xqxuYLvz5bDtJIqOJGACG_s1jA", 
"8784430243:AAFkbTInaUiOs9008S3WmRwMDIVV4xrXeB0", 
"8664249492:AAGqfP0pWaIAXZ5jMltrrmv6eccuxKaV7cY", 
"8566927648:AAEDnu8VSBdjbC8rVrZkCkswPDqOiWefwTA", 
"8583287323:AAG-yX5Mqp8kzGHCmuSyDHJoaAY981_QMKw", 
"8739732341:AAFdwggwm56XEJ_HOA58M6pY_xLzRzZrt_E", 
"8670134441:AAH8OQbjfelUIJBH5lHlGWfdHkh1Zc67Q6g", 
"8142087571:AAFc2TJbJnZunxLwE4uQSGAnCR20CkaOXdA", 
"8612664692:AAFmX7Mdl-BTXNnysgdZ4bcZVqKlv03mXSg", 
]

OWNER_ID = 8703179615
SUDO_FILE = "susdo.json"        

# ==================== TEXTS ====================
RAID_TEXTS = [
"💘हिजड़े💘",
	"🦇मादरचोद🦇",
	"🌙झाटू🌙",
	"🌷𝑇𝑀𝑅?🌷",
	"💔गरीब💔",
	"❤️𝐺𝑈𝐿𝐴𝐴𝑀❤️",
	"💗𝑇𝑀𝐾𝐵💗",
	"🎀𝐿𝑈𝑁𝐷 𝐿𝐸🎀",
	"😝𝐿𝑈𝑁 𝑇𝐸 𝐵𝐴𝐽😝",
	"🤮𝐵𝐾𝐿🤮",
"🌸𝑀𝐾𝐿🌸",
"🖤𝐶𝐻𝑈𝐷🖤",
]

EMOJI_POOL = ["💔", "😖", "🦋", "🤍", "🔥", "⁉️", "😞", "👾", "🤤", "😋", "😛", "👌", "☺️", "😝", "😕", "🙂", "🤛", "🤜", "🤚", "👋", "🫶", "🙌", "👐", "✍️", "🤟", "🤲", "🙏", "💅", "🩷", "🧡", "💛", "💚", "❤️", "🩹", "❣️", "💕", "💞", "💟", "💝", "💘", "💖", "💓", "💗", "💌", "💢", "💥", "💤", "💦", "💨", "❤️‍🔥", "☮️", "🗿", "👑", "🩵", "🍁", "🌷", "❤️‍🩹", "👞", "🤮", "🤣", "😭", "🥺", "😁", "👿", "🚀", "🥹", "😬", "🙄", "😎", "👽", "👾", "😈", "👹", "🌸", "🙀", "🐒", "🦁", "🐅", "🦓", "🐮", "🐉", "🦖", "🦕", "🐲", "🦎", "🐴", "🧃", "🎗️"]

# ==================== STATE ====================
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r") as f:
            SUDO_USERS = set(int(x) for x in json.load(f))
    except:
        SUDO_USERS = {OWNER_ID}
else:
    SUDO_USERS = {OWNER_ID}

def save_sudo():
    with open(SUDO_FILE, "w") as f:
        json.dump(list(SUDO_USERS), f)

group_tasks = {}
spam_tasks = {}
slide_tasks = {}
slide_targets = set()
slidespam_targets = set()
apps, bots = [], []
delay = 0.05

# ==================== DECORATORS ====================
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id not in SUDO_USERS:
            await update.message.reply_text("❌ Not authorized")
            return
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != OWNER_ID:
            await update.message.reply_text("❌ Owner only")
            return
        return await func(update, context)
    return wrapper

# ==================== AUTO PROMOTE ALL BOTS (FIXED) ====================
async def auto_promote_all_bots(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.my_chat_member:
            return

        chat = update.my_chat_member.chat
        new = update.my_chat_member.new_chat_member
        old = update.my_chat_member.old_chat_member

        # Trigger only when THIS bot becomes admin
        if not isinstance(new, ChatMemberAdministrator):
            return
        if isinstance(old, ChatMemberAdministrator):
            return
        if not new.can_promote_members:
            return

        promoted = 0
        me_id = context.bot.id

        for bot in bots:
            try:
                info = await bot.get_me()

                # Skip itself
                if info.id == me_id:
                    continue

                await context.bot.promote_chat_member(
                    chat_id=chat.id,
                    user_id=info.id,
                    can_manage_chat=True,
                    can_delete_messages=True,
                    can_manage_video_chats=True,
                    can_restrict_members=True,
                    can_change_info=True,
                    can_invite_users=True,
                    can_pin_messages=True,
                    can_promote_members=False,
                )

                promoted += 1
                await asyncio.sleep(0.5)

            except Exception:
                pass

        if promoted:
            await context.bot.send_message(
                chat.id,
                f"🦊 - Auto-promoted {promoted}/{len(bots)} bots"
            )

    except Exception:
        pass
        
# ==================== LOOP FUNCTIONS ====================
async def nc_raid_loop(bot, chat_id, base):
    """NC with RAID TEXTS"""
    i = 0
    while True:
        try:
            patterns = [
                f"{base} {RAID_TEXTS[i % len(RAID_TEXTS)]}",
                f"{RAID_TEXTS[i % len(RAID_TEXTS)]} {base}",
                f"{base}{RAID_TEXTS[i % len(RAID_TEXTS)]}",
                f"{RAID_TEXTS[(i+1) % len(RAID_TEXTS)]} {base}",
                f"{base} {RAID_TEXTS[(i+2) % len(RAID_TEXTS)]}",
            ]

            for j in range(5):
                await bot.set_chat_title(chat_id, patterns[j])
                await asyncio.sleep(0.01)

            i += 1
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(0.5)

async def nc_emoji_loop(bot, chat_id, base):
    """NC with EMOJI POOL"""
    i = 0
    while True:
        try:
            patterns = [
                f"{base} {EMOJI_POOL[i % len(EMOJI_POOL)]}",
                f"{EMOJI_POOL[i % len(EMOJI_POOL)]} {base}",
                f"{base}{EMOJI_POOL[i % len(EMOJI_POOL)]}",
                f"{EMOJI_POOL[(i+1) % len(EMOJI_POOL)]} {base}",
                f"{base} {EMOJI_POOL[(i+2) % len(EMOJI_POOL)]}",
            ]

            for j in range(5):
                await bot.set_chat_title(chat_id, patterns[j])
                await asyncio.sleep(0.01)

            i += 1
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(0.5)

async def nc_count_loop(bot, chat_id, base):
    """NC with RANDOM EMOJI + COUNTING"""
    emoji = random.choice(EMOJI_POOL)
    count = 1

    while True:
        try:
            patterns = [
                f"{base} {emoji} {count}",
                f"{emoji} {base} {count}",
                f"{count} {base} {emoji}",
                f"{base} {count} {emoji}",
                f"{emoji} {count} {base}",
            ]

            for j in range(5):
                await bot.set_chat_title(chat_id, patterns[j])
                await asyncio.sleep(0.01)

            count += 1
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(0.5)

async def spam_loop(bot, chat_id, text):
    """Spam loop"""
    while True:
        try:
            await bot.send_message(chat_id, text)
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(1)

async def slide_loop(bot, chat_id, base):
    """Slide spam with RAID TEXTS"""
    i = 0
    while True:
        try:
            text = f"{base} {RAID_TEXTS[i % len(RAID_TEXTS)]}"
            await bot.send_message(chat_id, text)
            i += 1
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(1)

# ==================== COMMANDS ====================
@only_sudo
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f" **EREN BOT**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🤖 Bots: {len(bots)}\n"
        f"⚡ Speed: {delay}s\n"
        f"👥 Sudo: {len(SUDO_USERS)}\n\n"
        f"Use /help for commands",
        parse_mode='Markdown'
    )

@only_sudo
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "** 1 BOT COMMANDS**\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "**🔥 NAME CHANGE:**\n"
        "• `/nc <base>` - NC with raid texts\n"
        "• `/n <base>` - NC with emojis\n"
        "• `/ncc <base>` - NC with emoji + counting\n"
        "• `/stop` - Stop all NC\n\n"
        "**💬 SPAM:**\n"
        "• `/spam <text>` - Start spam\n"
        "• `/stops` - Stop spam\n\n"
        "**⚡ SLIDE:**\n"
        "• `/slide <base>` - Slide spam with raid texts\n"
        "• `/stopslide` - Stop slide\n\n"
        "**🎯 TARGET :**\n"
        "• `/aim` (reply) - Target user\n"
        "• `/hold` (reply) - Remove target\n\n"
        "**⚙️ CONTROL:**\n"
        "• `/speed <sec>` - Set delay\n"
        "• `/stat` - Status\n"
        "• `/kill` - Stop all\n\n"
        "**👑 (Owner):**\n"
        "• `/approve` (reply)\n"
        "• `/reject` (reply)\n"
        "• `/catalouge`\n\n"
        "**🎉 AUTO FEATURES:**\n"
        "• Auto-promote all bots when one becomes admin",
        parse_mode='Markdown'
    )

# ==================== NC COMMANDS ====================
@only_sudo
async def nc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """NC with RAID TEXTS"""
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: `/nc <base>`", parse_mode='Markdown')

    base = " ".join(context.args)
    chat_id = update.message.chat_id

    if chat_id in group_tasks:
        for task in group_tasks[chat_id]:
            task.cancel()

    tasks = []
    for bot in bots:
        task = asyncio.create_task(nc_raid_loop(bot, chat_id, base))
        tasks.append(task)

    group_tasks[chat_id] = tasks
    await update.message.reply_text(
        f"🔥 **NC RAID STARTED**\n"
        f"📝 Base: `{base}`\n"
        f"💀 Mode: Raid Texts\n"
        f"🤖 Bots: {len(bots)}",
        parse_mode='Markdown'
    )

@only_sudo
async def n_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """NC with EMOJI POOL"""
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: `/n <base>`", parse_mode='Markdown')

    base = " ".join(context.args)
    chat_id = update.message.chat_id

    if chat_id in group_tasks:
        for task in group_tasks[chat_id]:
            task.cancel()

    tasks = []
    for bot in bots:
        task = asyncio.create_task(nc_emoji_loop(bot, chat_id, base))
        tasks.append(task)

    group_tasks[chat_id] = tasks
    await update.message.reply_text(
        f"🦋 **NC EMOJI STARTED**\n"
        f"📝 Base: `{base}`\n"
        f"😋 Mode: Emoji Pool\n"
        f"🤖 Bots: {len(bots)}",
        parse_mode='Markdown'
    )

@only_sudo
async def ncc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """NC with RANDOM EMOJI + COUNTING"""
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: `/ncc <base>`", parse_mode='Markdown')

    base = " ".join(context.args)
    chat_id = update.message.chat_id

    if chat_id in group_tasks:
        for task in group_tasks[chat_id]:
            task.cancel()

    tasks = []
    for bot in bots:
        task = asyncio.create_task(nc_count_loop(bot, chat_id, base))
        tasks.append(task)

    group_tasks[chat_id] = tasks
    emoji = random.choice(EMOJI_POOL)

    await update.message.reply_text(
        f"🔢 **NC COUNT STARTED**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📝 Base: `{base}`\n"
        f"🎲 Emoji: {emoji}\n"
        f"🔢 Mode: Counting (1,2,3...)\n"
        f"🤖 Bots: {len(bots)}",
        parse_mode='Markdown'
    )

@only_sudo
async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop all NC"""
    chat_id = update.message.chat_id

    if chat_id in group_tasks:
        for task in group_tasks[chat_id]:
            task.cancel()
        del group_tasks[chat_id]
        await update.message.reply_text("✅ **NC STOPPED**", parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ No active NC")

# ==================== SPAM COMMANDS ====================
@only_sudo
async def spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: `/spam <text>`", parse_mode='Markdown')

    text = " ".join(context.args)
    chat_id = update.message.chat_id

    if chat_id in spam_tasks:
        for task in spam_tasks[chat_id]:
            task.cancel()

    tasks = []
    for bot in bots:
        task = asyncio.create_task(spam_loop(bot, chat_id, text))
        tasks.append(task)

    spam_tasks[chat_id] = tasks
    await update.message.reply_text(
        f"💬 **SPAM STARTED**\n"
        f"📝 Text: `{text}`",
        parse_mode='Markdown'
    )

@only_sudo
async def stops_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id

    if chat_id in spam_tasks:
        for task in spam_tasks[chat_id]:
            task.cancel()
        del spam_tasks[chat_id]
        await update.message.reply_text("✅ **SPAM STOPPED**", parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ No active spam")

# ==================== SLIDE COMMANDS ====================
@only_sudo
async def slide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Slide spam with base + RAID TEXTS"""
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: `/slide <base>`", parse_mode='Markdown')

    base = " ".join(context.args)
    chat_id = update.message.chat_id

    if chat_id in slide_tasks:
        for task in slide_tasks[chat_id]:
            task.cancel()

    tasks = []
    for bot in bots:
        task = asyncio.create_task(slide_loop(bot, chat_id, base))
        tasks.append(task)

    slide_tasks[chat_id] = tasks
    await update.message.reply_text(
        f"⚡ **SLIDE SPAM STARTED**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📝 Base: `{base}`\n"
        f"💀 Mode: Raid Texts\n"
        f"🤖 Bots: {len(bots)}",
        parse_mode='Markdown'
    )

@only_sudo
async def stopslide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop slide spam"""
    chat_id = update.message.chat_id

    if chat_id in slide_tasks:
        for task in slide_tasks[chat_id]:
            task.cancel()
        del slide_tasks[chat_id]
        await update.message.reply_text("✅ **SLIDE STOPPED**", parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ No active slide")

# ==================== OLD TARGET COMMANDS ====================
@only_sudo
async def aim_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")

    target_id = update.message.reply_to_message.from_user.id
    slide_targets.add(target_id)
    await update.message.reply_text(f"🎯 Target locked: `{target_id}`", parse_mode='Markdown')

@only_sudo
async def hold_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")

    target_id = update.message.reply_to_message.from_user.id
    slide_targets.discard(target_id)
    await update.message.reply_text(f"🛑 Target removed: `{target_id}`", parse_mode='Markdown')

# ==================== CONTROL COMMANDS ====================
@only_sudo
async def speed_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay

    if not context.args:
        return await update.message.reply_text(f"⏱️ Current delay: `{delay}s`", parse_mode='Markdown')

    try:
        delay = max(0.01, float(context.args[0]))
        await update.message.reply_text(
            f"✅ **DELAY SET**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"⚡ New delay: `{delay}s`",
            parse_mode='Markdown'
        )
    except:
        await update.message.reply_text("❌ Invalid number")

@only_sudo
async def stat_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nc_count = sum(len(tasks) for tasks in group_tasks.values())
    spam_count = sum(len(tasks) for tasks in spam_tasks.values())
    slide_count = sum(len(tasks) for tasks in slide_tasks.values())

    await update.message.reply_text(
        f"📊 **BOT STATUS**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🤖 Bots: `{len(bots)}`\n"
        f"⚡ Delay: `{delay}s`\n"
        f"👥 Sudo: `{len(SUDO_USERS)}`\n\n"
        f"**Active Tasks:**\n"
        f"• NC: `{nc_count}`\n"
        f"• Spam: `{spam_count}`\n"
        f"• Slide: `{slide_count}`\n"
        f"• Old Targets: `{len(slide_targets)}`",
        parse_mode='Markdown'
    )

@only_sudo
async def kill_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    stopped = 0

    for chat_tasks in group_tasks.values():
        for task in chat_tasks:
            task.cancel()
            stopped += 1
    group_tasks.clear()

    for chat_tasks in spam_tasks.values():
        for task in chat_tasks:
            task.cancel()
            stopped += 1
    spam_tasks.clear()

    for chat_tasks in slide_tasks.values():
        for task in chat_tasks:
            task.cancel()
            stopped += 1
    slide_tasks.clear()

    slide_targets.clear()
    slidespam_targets.clear()

    await update.message.reply_text(
        f"🛑 **ALL KILLED**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚙️ Stopped: `{stopped}` tasks",
        parse_mode='Markdown'
    )

# ==================== SUDO MANAGEMENT ====================
@only_owner
async def approve_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")

    uid = update.message.reply_to_message.from_user.id
    SUDO_USERS.add(uid)
    save_sudo()
    await update.message.reply_text(f"✅ **APPROVED**\n👤 User: `{uid}`", parse_mode='Markdown')

@only_owner
async def reject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")

    uid = update.message.reply_to_message.from_user.id
    if uid in SUDO_USERS:
        SUDO_USERS.remove(uid)
        save_sudo()
        await update.message.reply_text(f"🗑️ **ACCESS REJECTED**\n👤 User: `{uid}`", parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ User not sudo")

@only_sudo
async def catalouge_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sudo_text = "**👑 APPROVED USERS*"
    for uid in SUDO_USERS:
        role = "👑 OWNER" if uid == OWNER_ID else "⚡ ADMINS"
        sudo_text += f"{role} - `{uid}`\n"
    await update.message.reply_text(sudo_text, parse_mode='Markdown')

# ==================== AUTO REPLIES (OLD SYSTEM) ====================
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id

    if uid in slide_targets:
        for text in RAID_TEXTS[:3]:
            await update.message.reply_text(text)
            await asyncio.sleep(0.1)

    if uid in slidespam_targets:
        for text in RAID_TEXTS:
            await update.message.reply_text(text)
            await asyncio.sleep(0.05)

# ==================== APP SETUP ====================
def build_app(token):
    app = Application.builder().token(token).concurrent_updates(True).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))

    # NC commands
    app.add_handler(CommandHandler("nc", nc_cmd))
    app.add_handler(CommandHandler("n", n_cmd))
    app.add_handler(CommandHandler("ncc", ncc_cmd))
    app.add_handler(CommandHandler("stop", stop_cmd))

    # Spam
    app.add_handler(CommandHandler("spam", spam_cmd))
    app.add_handler(CommandHandler("stops", stops_cmd))

    # Slide
    app.add_handler(CommandHandler("slide", slide_cmd))
    app.add_handler(CommandHandler("stopslide", stopslide_cmd))

    # Old target system
    app.add_handler(CommandHandler("aim", aim_cmd))
    app.add_handler(CommandHandler("hold", hold_cmd))

    # Control
    app.add_handler(CommandHandler("speed", speed_cmd))
    app.add_handler(CommandHandler("stat", stat_cmd))
    app.add_handler(CommandHandler("kill", kill_cmd))

    # Sudo
    app.add_handler(CommandHandler("approve", approve_cmd))
    app.add_handler(CommandHandler("reject", reject_cmd))
    app.add_handler(CommandHandler("catalouge", catalouge_cmd))

# Auto-promote handler
    app.add_handler(
        ChatMemberHandler(
            auto_promote_all_bots,
            ChatMemberHandler.MY_CHAT_MEMBER
        )
    )

    # Auto replies
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            auto_replies
        )
    )

    return app

async def run_all_bots():
    global apps, bots

    print("⚡ Initializing EREN Bot...")
    for token in TOKENS:
        if token.strip():
            try:
                app = build_app(token)
                apps.append(app)
                bots.append(app.bot)
            except Exception as e:
                print(f"❌ Init error: {e}")

    print(f"🚀 Starting {len(bots)} bots...")
    for app in apps:
        try:
            await app.initialize()
            await app.start()
            await app.updater.start_polling(drop_pending_updates=True)
        except Exception as e:
            print(f"❌ Start error: {e}")

    print(f"✅ {len(bots)} bots running!")
    print(f"👑 Owner: {OWNER_ID}")
    print(f"👥 Sudo: {len(SUDO_USERS)}")
    print(f"⚡ Speed: {delay}s")
    print(f"🔥 /nc - Raid texts")
    print(f"🦋 /n - Emoji pool")
    print(f"🔢 /ncc - Emoji + counting")
    print(f"⚡ /slide <base> - Slide spam")
    print(f"🛑 /stopslide - Stop slide")
    print(f"🎉 Auto-promote enabled!")

    await asyncio.Event().wait()

if __name__ == "__main__":
    try:
        asyncio.run(run_all_bots())
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    except Exception as e:
        print(f"❌ Error: {e}")