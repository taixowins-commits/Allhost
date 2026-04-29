# vaggu_bot_v14_final_fixed.py
import asyncio
import json
import os
import random
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from telegram.error import BadRequest
import logging
from gtts import gTTS
import io

# ---------------------------
# CONFIG
# ---------------------------
TOKENS = [
 "8726255746:AAHwmyIIHCuAzU7W5LU44KjdjXynZ-O-FwQ", 
"8119106894:AAFiAX-4fPoeYV3m9gVM1-VOuxOPXbglH7E", 
"8392688804:AAEc38RqTVEgVl_zZe79nGAhQv2zbTgV93g", 
"8445338692:AAEYuuVbS81iq_ZLKyqr8lQJom1c_RxVEcA", 
"8569226529:AAEhDwMXsJgm1jzvlJc9C3t5jz_ZFDrLuR0", 
"8525602775:AAFbHsZ2ha9rpq6G2_Zt4VptMP5LI-4E3ug", 
"7259354825:AAEyijHyu2sEc3vKMGnZaiPGE7NlQsEJQHk", 
"8539010140:AAGD_KRHTI0pQc-P5j6u45TBiW-zXhlh69Y", 
"8568962025:AAHM7eniDo8Uk-PU-meEW0MofwCxbJlie_4", 
"8119106894:AAFiAX-4fPoeYV3m9gVM1-VOuxOPXbglH7E",
]

OWNER_ID = 7192675751
rights_FILE = "rights.json"
STICKER_FILE = "stickers.json"

ACTIVE_GROUP_CHATS = set()

# ---------------------------
# TEXTS
# ---------------------------
RAID_TEXTS = [
    "𓂃˖˳·˖ ִֶָ ⋆[HIJDA]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[GAY]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[R9D]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[CHAMAR]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[GAREEB]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[LND LE]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[तेरी मा रंडी]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[चुदाई खा]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ GAND MARA ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[JNL]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ TMKC ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ TBKC ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ TMKL ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ KMZR ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ BAUNA ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ KALWA ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ MOTE ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ MA CHUDA ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ BEHEN CHOD ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ MADARCHOD ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
    "𓂃˖˳·˖ ִֶָ ⋆[ KUTTA CHOD ]⋆ ִֶָ˖·˳˖𓂃 ִֶָ",
]

NCEMO_EMOJIS = ["──(🩷)──ᴅᴏɢ","──(🤍)──ᴅᴏɢ","──(🩶)──ᴅᴏɢ","──(🖤)──ᴅᴏɢ","──(🤎)──ᴅᴏɢ","──(💜)──ᴅᴏɢ","──(💙)──ᴅᴏɢ","──(🩵)──ᴅᴏɢ","──(💚)──ᴅᴏɢ","──(💛)──ᴅᴏɢ","──(🧡)──ᴅᴏɢ","──(❤️)──ᴅᴏɢ","──(🩷)──ᴅᴏɢ","──(🤍)──ᴅᴏɢ","──(🩶)──ᴅᴏɢ","──(🖤)──ᴅᴏɢ","──(🤎)──ᴅᴏɢ","──(💜)──ᴅᴏɢ","──(💙)──ᴅᴏɢ","──(🩵)──ᴅᴏɢ","──(💚)──ᴅᴏɢ","──(💛)──ᴅᴏɢ","──(🧡)──ᴅᴏɢ","──(❤️)──ᴅᴏɢ","──(🩷)──ᴅᴏɢ","──(🤍)──ᴅᴏɢ","──(🩶)──ᴅᴏɢ","──(🖤)──ᴅᴏɢ","──(🤎)──ᴅᴏɢ","──(💜)──ᴅᴏɢ","──(💙)──ᴅᴏɢ","──(🩵)──ᴅᴏɢ","──(💚)──ᴅᴏɢ","──(💛)──ᴅᴏɢ","──(🧡)──ᴅᴏɢ","──(❤️)──ᴅᴏɢ","──(🩷)──ᴅᴏɢ","──(🤍)──ᴅᴏɢ","──(🩶)──ᴅᴏɢ","──(🖤)──ᴅᴏɢ","──(🤎)──ᴅᴏɢ","──(💜)──ᴅᴏɢ","──(💙)──ᴅᴏɢ","──(🩵)──ᴅᴏɢ","──(💚)──ᴅᴏɢ","──(💛)──ᴅᴏɢ","──(🧡)──ᴅᴏɢ","──(❤️)──ᴅᴏɢ" ]
exonc_TEXTS = [
    "➛ 「🌹」", "➛ 「🌻」", "➛「 🌼」", "➛ 「🌷」", "➛ 「🌺」",
    "➛ 「🌸」", "➛ 「💐」", "➛ 「🪻」", "➛ 「🌼」", "➛ 「🌻」",
    "➛ 「🌹」", "➛ 「🌷」", "➛ 「🌺」", "➛ 「🌸」", "➛ 「💮」",
    "➛ 「🏵️」", "➛ 「🌻」", "➛ 「🌼」", "➛ 「🌹」", "➛ 「🌷」",
    "➛ 「🌺」", "➛ 「🌸」"
]

# FUCK TEXTS
FUCK_TEXTS = {
    1: "──(😈)──нιנ∂є",
    2: "──(🥶)──ƒυ¢к уσυ", 
    3: "──(🤢)──тєяα вααρ Ƭᴀɨ᥊ට",
    4: "──(🫩)──мαα ¢нυ∂α",
    5: "──(🥴)──кαмzσя нαι тυ"
}

# Emoji sets for FUCK
HEART_EMOJIS = ["(❤️)࿐", "(🩷)࿐", "(🧡)࿐", "(💛)࿐", "(💚)࿐", "(💙)࿐", "(🩵)࿐", "(💜)࿐", "(🖤)࿐", "(🩶)࿐", "(🤎)࿐", "(🤍)࿐", "(💞)࿐", "(💕)࿐", "(💔)࿐", "(💗)࿐", "(💖)࿐", "(❤️‍🩹)࿐", "(💘)࿐", "(💝)࿐", "(💓)࿐", "(💟)࿐", "(❣️)࿐", "(❤️‍🔥)࿐"]
FLAG_EMOJIS = ["🇨🇾࿐","🇦🇨࿐","🇦🇩࿐","🇦🇪࿐","🇦🇫࿐", "🇦🇬࿐","🇦🇴࿐","🇦🇶࿐","🇦🇸࿐","🇦🇺࿐","🇧🇦࿐","🇧🇩࿐","🇦🇺࿐","🇧🇯࿐","🇧🇴࿐","🇧🇶࿐","🇧🇮࿐","🇧🇯࿐","🇧🇱࿐","🇧🇳࿐","🇧🇴࿐","🇧🇶࿐","🇧🇷࿐","🇧🇸࿐","🇧🇹࿐","🇧🇻࿐","🇧🇼࿐",
]

# ---------------------------
# GLOBAL STATE
# ---------------------------
vanitas_mode = False
vanitas_name = ""
vanitas_spam_text = ""

multinc_mode = False
multinc_name = ""
multispam_mode = False  
multispam_text = ""

# Task dictionaries
group_tasks = {}         
spam_tasks = {}
reaction_tasks = {}
sticker_tasks = {}
flood_tasks = {}
autoreply_tasks = {}
vanitas_tasks = {}
multinc_tasks = {}
multispam_tasks = {}
raid_tasks = {}
swipe_tasks = {}
pswipe_tasks = {}
glitchspam_tasks = {}
rainbowspam_tasks = {}
numberspam_tasks = {}
gcnc_tasks = {}
ncemo_tasks = {}
ncbaap_tasks = {}
exonc_tasks = {}
fuck_tasks = {}

# Load data
if os.path.exists(rights_FILE):
    try:
        with open(rights_FILE, "r") as f:
            rights_USERS = set(int(x) for x in json.load(f))
    except:
        rights_USERS = {OWNER_ID}
else:
    rights_USERS = {OWNER_ID}

# Ensure Owner ID is always in rights
rights_USERS.add(OWNER_ID)

if os.path.exists(STICKER_FILE):
    try:
        with open(STICKER_FILE, "r") as f:
            user_stickers = json.load(f)
    except:
        user_stickers = {}
else:
    user_stickers = {}

def save_rights():
    with open(rights_FILE, "w") as f: 
        json.dump(list(rights_USERS), f)

def save_stickers():
    with open(STICKER_FILE, "w") as f: 
        json.dump(user_stickers, f)

# DELAYS
delay = 0.03
spam_delay = 0.1
reaction_delay = 0.5
raid_delay = 0.15
swipe_delay = 0.15
flood_delay = 0.05

logging.basicConfig(level=logging.INFO)

# ---------------------------
# DECORATORS
# ---------------------------
def only_rights(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user:
            return
        uid = update.effective_user.id
        # FIX: Check hardcoded OWNER_ID first, then the authorized set
        if uid == OWNER_ID or uid in rights_USERS:
            return await func(update, context)
        else:
            await update.message.reply_text("NIGGA STAY WAY ")
            return
    return wrapper

# ============================
# rights MANAGEMENT COMMANDS
# ============================

@only_rights
async def rights(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add user to rights"""
    if not context.args:
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        else:
            return await update.message.reply_text("⚠️ Usage: /rights <user_id> or reply to user's message")
    else:
        try:
            user_id = int(context.args[0])
        except ValueError:
            return await update.message.reply_text("❌ Invalid user ID. Must be a number.")
    
    if user_id == OWNER_ID:
        return await update.message.reply_text("✅ User is already Owner.")
    
    if user_id in rights_USERS:
        await update.message.reply_text("✅ User is already rights.")
    else:
        rights_USERS.add(user_id)
        save_rights()
        await update.message.reply_text(f"✅ Added {user_id} to rights users.")

@only_rights
async def unrights(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove user from rights"""
    if not context.args:
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        else:
            return await update.message.reply_text("⚠️ Usage: /unrights <user_id> or reply to user's message")
    else:
        try:
            user_id = int(context.args[0])
        except ValueError:
            return await update.message.reply_text("❌ Invalid user ID. Must be a number.")
    
    # Don't allow removing owner
    if user_id == OWNER_ID:
        return await update.message.reply_text("❌ Cannot remove owner.")
    
    if user_id in rights_USERS:
        rights_USERS.remove(user_id)
        save_rights()
        await update.message.reply_text(f"✅ Removed {user_id} from rights users.")
    else:
        await update.message.reply_text("❌ User is not in rights list.")

@only_rights
async def listrights(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all rights users"""
    rights_list = "\n".join([f"🆔 {user_id}" for user_id in rights_USERS])
    await update.message.reply_text(f"👑 rights Users ({len(rights_USERS)}):\n{rights_list if rights_list else 'No rights users'}")

# ============================
# FUCK SPAM SYSTEM
# ============================

@only_rights
async def fuck(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """FUCK Spam System"""
    if not context.args or len(context.args) < 2:
        return await update.message.reply_text("⚠️ Usage: /fuck <1-5> <name>\nExample: /fuck 3 RANDOM")
    
    try:
        option = int(context.args[0])
        name = " ".join(context.args[1:])
        if option not in range(1, 6):
            return await update.message.reply_text("❌ Option must be 1-5")
    except ValueError:
        return await update.message.reply_text("❌ First argument must be a number 1-5")
    
    chat_id = update.message.chat_id
    if chat_id in fuck_tasks:
        for task in fuck_tasks[chat_id]:
            task.cancel()
        del fuck_tasks[chat_id]
    
    base_text = FUCK_TEXTS[option]
    
    async def fuck_loop(bot, chat_id, option, name, base_text):
        emoji_cycle = 0
        while True:
            try:
                message_text = f"{name} {base_text}"
                if option == 1:
                    emoji = HEART_EMOJIS[emoji_cycle % len(HEART_EMOJIS)]
                    message_text += f" {emoji}"
                    emoji_cycle += 1
                elif option == 4:
                    emoji = FLAG_EMOJIS[emoji_cycle % len(FLAG_EMOJIS)]
                    message_text += f" {emoji}"
                    emoji_cycle += 1
                
                await bot.send_message(chat_id, message_text)
                await asyncio.sleep(spam_delay)
            except Exception:
                await asyncio.sleep(0.2)
    
    tasks = []
    for bot in bots:
        task = asyncio.create_task(fuck_loop(bot, chat_id, option, name, base_text))
        tasks.append(task)
    
    fuck_tasks[chat_id] = tasks
    
    option_names = {
        1: "लंड चूस (Hearts)",
        2: "Teri Maa Kitne Baje Chudi ---> (White)",
        3: "Tera Baap Waha Majduri Kar Raha Aur Tu Idhar Apni Maa Chuda Raha (Black)", 
        4: "TᴜᴍʜᴀʀE Pɪᴛᴀsʜʀᴇᴇ Ƭᴀɨ᥊ට (Flag)",
        5: "TᴇʀI BᴇʜᴇN Kᴇ BʜᴏsᴅE MᴇɪN AᴛᴛᴀᴄK (Wizard/Fantasy)"
    }
    await update.message.reply_text(f"🎯 Fᴜᴄᴋ Aᴄᴛɪᴠᴀᴛᴇᴅ!\nOption: {option} - {option_names[option]}\nTarget: {name}")

@only_rights
async def sfuck(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in fuck_tasks:
        for task in fuck_tasks[chat_id]:
            task.cancel()
        del fuck_tasks[chat_id]
        await update.message.reply_text("🛑 Fᴜᴄᴋ Sᴛᴏᴘᴘᴇᴅ 🔥!")
    else:
        await update.message.reply_text("❌ Nᴏ Aᴄᴛɪᴠᴇ Fᴜᴄᴋ Sᴘᴀᴍ")

# ============================
# MULTI-GROUP FUNCTIONS
# ============================

@only_rights
async def multinc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global multinc_mode, multinc_name
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /multinc <name>")
    
    multinc_name = " ".join(context.args)
    multinc_mode = True
    
    if multinc_tasks:
        for chat_id in list(multinc_tasks.keys()):
            for task in multinc_tasks[chat_id]:
                task.cancel()
        multinc_tasks.clear()
    
    async def multinc_loop(bot, chat_id, name):
        i = 0
        while multinc_mode:
            try:
                text = f"{name} {RAID_TEXTS[i % len(RAID_TEXTS)]}"
                await bot.set_chat_title(chat_id, text)
                i += 1
                await asyncio.sleep(1)
            except:
                await asyncio.sleep(2)
    
    for group_id in list(ACTIVE_GROUP_CHATS):
        tasks = []
        for bot in bots:
            task = asyncio.create_task(multinc_loop(bot, group_id, multinc_name))
            tasks.append(task)
        multinc_tasks[group_id] = tasks
    
    await update.message.reply_text(f"🌐 Mᴜʟᴛɪ-Nᴄ Aᴄᴛɪᴠᴀᴛᴇᴅ!\nName: {multinc_name}\nGroups: {len(ACTIVE_GROUP_CHATS)}")

@only_rights
async def stopmultinc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global multinc_mode
    multinc_mode = False
    for chat_id in list(multinc_tasks.keys()):
        for task in multinc_tasks[chat_id]:
            task.cancel()
    multinc_tasks.clear()
    await update.message.reply_text("🛑 Mᴜʟᴛɪ-Nᴄ Sᴛᴏᴘᴘᴇᴅ!")

@only_rights
async def multispam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global multispam_mode, multispam_text
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /multispam <text>")
    
    multispam_text = " ".join(context.args)
    multispam_mode = True
    
    if multispam_tasks:
        for chat_id in list(multispam_tasks.keys()):
            for task in multispam_tasks[chat_id]:
                task.cancel()
        multispam_tasks.clear()
    
    async def multispam_loop(bot, chat_id, text):
        while multispam_mode:
            try:
                await bot.send_message(chat_id, text)
                await asyncio.sleep(2)
            except:
                await asyncio.sleep(3)
    
    for group_id in list(ACTIVE_GROUP_CHATS):
        tasks = []
        for bot in bots:
            task = asyncio.create_task(multispam_loop(bot, group_id, multispam_text))
            tasks.append(task)
        multispam_tasks[group_id] = tasks
    
    await update.message.reply_text(f"🌐 Mᴜʟᴛɪ-Sᴘᴀᴍ Aᴄᴛɪᴠᴀᴛᴇᴅ!\nText: {multispam_text}\nGroups: {len(ACTIVE_GROUP_CHATS)}")

@only_rights
async def stopmultispam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global multispam_mode
    multispam_mode = False
    for chat_id in list(multispam_tasks.keys()):
        for task in multispam_tasks[chat_id]:
            task.cancel()
    multispam_tasks.clear()
    await update.message.reply_text("🛑Mᴜʟᴛɪ-Sᴘᴀᴍ Sᴛᴏᴘᴘᴇᴅ !")

# ============================
# AUTO-REPLY SYSTEM
# ============================

@only_rights
async def autoreply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args or len(context.args) < 2:
        return await update.message.reply_text("⚠️ Usage: /autoreply <trigger> <reply>")
    
    trigger = context.args[0]
    reply = " ".join(context.args[1:])
    chat_id = update.message.chat_id
    
    if chat_id not in autoreply_tasks:
        autoreply_tasks[chat_id] = {}
    
    async def reply_loop(bot, chat_id, trigger, reply):
        while True:
            try:
                await asyncio.sleep(1)
            except:
                await asyncio.sleep(2)
    
    tasks = []
    for bot in bots:
        task = asyncio.create_task(reply_loop(bot, chat_id, trigger, reply))
        tasks.append(task)
    
    autoreply_tasks[chat_id][trigger] = {'tasks': tasks, 'reply': reply}
    await update.message.reply_text(f"🤖 Aᴜᴛᴏ-Rᴇᴘʟʏ Sᴇᴛ!\nTrigger: {trigger}\nReply: {reply}")

@only_rights
async def stopautoreply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if context.args:
        trigger = context.args[0]
        if chat_id in autoreply_tasks and trigger in autoreply_tasks[chat_id]:
            for task in autoreply_tasks[chat_id][trigger]['tasks']:
                task.cancel()
            del autoreply_tasks[chat_id][trigger]
            await update.message.reply_text(f"🛑 Aᴜᴛᴏ-Rᴇᴘʟʏ Rᴇᴍᴏᴠᴇᴅ Fᴏʀ: {trigger}")
        else:
            await update.message.reply_text("❌ Nᴏ Aᴜᴛᴏ-Rᴇᴘʟʏ Fᴏᴜɴᴅ Fᴏʀ Tʜɪs Tʀɪɢɢᴇʀ")
    else:
        if chat_id in autoreply_tasks:
            for trigger in list(autoreply_tasks[chat_id].keys()):
                for task in autoreply_tasks[chat_id][trigger]['tasks']:
                    task.cancel()
            del autoreply_tasks[chat_id]
            await update.message.reply_text("🛑 Aʟʟ Aᴜᴛᴏ-Rᴇᴘʟɪᴇs Sᴛᴏᴘᴘᴇᴅ!")
        else:
            await update.message.reply_text("❌ Nᴏ Aᴄᴛɪᴠᴇ Aᴜᴛᴏ-Rᴇᴘʟɪᴇs")

# ============================
# STICKER SYSTEM
# ============================

@only_rights
async def newsticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.sticker:
        return await update.message.reply_text("⚠️ Reply to a sticker with this command")
    
    sticker_id = update.message.reply_to_message.sticker.file_id
    user_id = update.effective_user.id
    if str(user_id) not in user_stickers:
        user_stickers[str(user_id)] = []
    
    user_stickers[str(user_id)].append(sticker_id)
    save_stickers()
    await update.message.reply_text(f"✅ Sᴛɪᴄᴋᴇʀ Aᴅᴅᴇᴅ!\nYou now have {len(user_stickers[str(user_id)])} stickers")

@only_rights
async def sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.message.chat_id
    
    if str(user_id) not in user_stickers or not user_stickers[str(user_id)]:
        return await update.message.reply_text("Nᴏ Sᴛɪᴄᴋᴇʀs Sᴀᴠᴇᴅ Uꜱᴇ /ɴᴇᴡꜱᴛɪᴄᴋᴇʀ Fɪʀꜱᴛ👿")
    
    if chat_id in sticker_tasks:
        for task in sticker_tasks[chat_id]:
            task.cancel()
    
    async def sticker_loop(bot, chat_id, stickers):
        while True:
            try:
                sticker_id = random.choice(stickers)
                await bot.send_sticker(chat_id, sticker_id)
                await asyncio.sleep(0.3)
            except:
                await asyncio.sleep(0.5)
    
    tasks = []
    for bot in bots:
        task = asyncio.create_task(sticker_loop(bot, chat_id, user_stickers[str(user_id)]))
        tasks.append(task)
    
    sticker_tasks[chat_id] = tasks
    await update.message.reply_text("🎨 Sᴛɪᴄᴋᴇʀ Sᴘᴀᴍ Sᴛᴀʀᴛᴇᴅ!")

@only_rights
async def stopsticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in sticker_tasks:
        for task in sticker_tasks[chat_id]:
            task.cancel()
        del sticker_tasks[chat_id]
        await update.message.reply_text("Cʜᴜᴅᴀɪ Rᴜᴋ Gʏɪ Hᴇ Bʜᴀɪ 😈!")
    else:
        await update.message.reply_text("❌Nʜɪ Cʜᴀʟ Rʜᴀ Hᴇ Sᴘᴀᴍ Lᴏᴡᴅᴇ")

@only_rights
async def delsticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) in user_stickers:
        user_stickers[str(user_id)] = []
        save_stickers()
        await update.message.reply_text("✅Aʟʟ Sᴛɪᴄᴋᴇʀs Cʟᴇᴀʀᴇᴅ!")
    else:
        await update.message.reply_text("❌Nᴏ Sᴛɪᴄᴋᴇʀs Fᴏᴜɴᴅ")

# ============================
# 1. NAME CHANGERS
# ============================

@only_rights
async def gcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /gcnc <name>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    if chat_id in gcnc_tasks:
        for t in gcnc_tasks[chat_id]: t.cancel()
    
    async def gcnc_loop(bot, chat_id, base):
        i = 0
        while True:
            try:
                await bot.set_chat_title(chat_id, f"{base} {RAID_TEXTS[i % len(RAID_TEXTS)]}")
                i += 1
                await asyncio.sleep(delay)
            except: await asyncio.sleep(1)
    
    tasks = [asyncio.create_task(gcnc_loop(b, chat_id, base)) for b in bots]
    gcnc_tasks[chat_id] = tasks
    await update.message.reply_text("⚡ Gᴄ Nᴀᴍᴇ Cʜᴀɴɢᴇʀ Sᴛᴀʀᴛᴇᴅ 😈!")

@only_rights
async def ncemo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /ncemo <name>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    if chat_id in ncemo_tasks:
        for t in ncemo_tasks[chat_id]: t.cancel()
    
    async def ncemo_loop(bot, chat_id, base):
        i = 0
        while True:
            try:
                await bot.set_chat_title(chat_id, f"{base} {NCEMO_EMOJIS[i % len(NCEMO_EMOJIS)]}")
                i += 1
     