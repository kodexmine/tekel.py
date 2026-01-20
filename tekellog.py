import requests
import telebot
import os
import time
import re

# --- AYARLAR ---
TOKEN = "8508841187:AAHsaBCEGR2QgVSiWkgGintDgbh-yRaTuvw"
ADMIN_ID = 8577444985 
PANEL_PASSWORD = "kodex3131"
BASE_URL = "https://free.zirveexec.com/api_public.php?site="
CHANNELS = ["@tekelarsiv", "@tekelchat"]

# Veri Dosyaları
USER_FILE = "users.txt"
BAN_FILE = "banned.txt"

bot = telebot.TeleBot(TOKEN)

# --- VERİ TABANI YÖNETİMİ ---

def save_data(file, data):
    if not os.path.exists(file): open(file, "w").close()
    with open(file, "r") as f:
        existing = f.read().splitlines()
    if str(data) not in existing:
        with open(file, "a") as f:
            f.write(str(data) + "\n")

def remove_data(file, data):
    if not os.path.exists(file): return
    with open(file, "r") as f:
        lines = f.read().splitlines()
    with open(file, "w") as f:
        for line in lines:
            if line != str(data):
                f.write(line + "\n")

def get_list(file):
    if not os.path.exists(file): return []
    with open(file, "r") as f:
        return f.read().splitlines()

def is_banned(user_id):
    return str(user_id) in get_list(BAN_FILE)

# --- BOT FONKSİYONLARI ---

def is_subscribed(user_id):
    for channel in CHANNELS:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                return False
        except: return False
    return True

def extract_pure_logs(text):
    lines = text.split('\n')
    pure_lines = []
    forbidden = ["free.zirveexec.com", "Sıra no:", "Sıraya alındı", "Para vererek", "dolandırıldınız", "Ücretsiz api", "Ücretli api", "₺", "Data", "ZirveExec", "Admin:", "http", "maksimum", "Sorgu başına"]
    for line in lines:
        line = line.strip()
        if not line or any(k in line for k in forbidden): continue
        if ":" in line and len(line) > 4: pure_lines.append(line)
    return "\n".join(pure_lines)

# --- KOMUTLAR ---

@bot.message_handler(commands=['start'])
def send_welcome(message):
    if is_banned(message.from_user.id):
        bot.reply_to(message, "🚫 *Sistemden banlandınız. Erişiminiz kesildi.*", parse_mode="Markdown")
        return
    
    save_data(USER_FILE, message.from_user.id)
    count = len(get_list(USER_FILE))
    
    welcome_text = (
        "🔥 *TEKELCRACK ELITE LOG SYSTEM* 🔥\n"
        "──────────────────────────────\n"
        "👥 *Toplam Kullanıcı:* `{}`\n\n"
        "📢 @tekelarsiv\n"
        "💬 @tekelchat\n\n"
        "✅ Kanallara katıldıktan sonra `/log siteadi` yazın.".format(count)
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(commands=['admin'])
def admin_login(message):
    if message.from_user.id != ADMIN_ID: return
    
    args = message.text.split()
    if len(args) > 1 and args[1] == PANEL_PASSWORD:
        users = get_list(USER_FILE)
        user_str = "\n".join([f"`{u}`" for u in users[-10:]]) # Son 10 kullanıcıyı gösterir
        
        msg = (
            "👑 *TEKELCRACK ADMIN PANEL* 👑\n"
            "──────────────────\n"
            f"👤 *Toplam Üye:* `{len(users)}` \n"
            f"🚫 *Banlı Sayısı:* `{len(get_list(BAN_FILE))}` \n\n"
            "📜 *Son Kayıtlar:*\n" + user_str + "\n\n"
            "🔨 *Yönetim Komutları:*\n"
            "• `/ban [id]` \n"
            "• `/unban [id]` \n"
            "• `/panel` (Özet)"
        )
        bot.reply_to(message, msg, parse_mode="Markdown")
    else:
        bot.reply_to(message, "❌ *Hatalı Şifre!*")

@bot.message_handler(commands=['ban'])
def ban_user(message):
    if message.from_user.id != ADMIN_ID: return
    args = message.text.split()
    if len(args) > 1:
        target = args[1]
        save_data(BAN_FILE, target)
        bot.reply_to(message, f"✅ `{target}` ID'li kullanıcı sistemden yasaklandı.", parse_mode="Markdown")
    else:
        bot.reply_to(message, "❗ Kullanım: `/ban [id]`")

@bot.message_handler(commands=['unban'])
def unban_user(message):
    if message.from_user.id != ADMIN_ID: return
    args = message.text.split()
    if len(args) > 1:
        target = args[1]
        remove_data(BAN_FILE, target)
        bot.reply_to(message, f"✅ `{target}` ID'li kullanıcının yasağı kaldırıldı.", parse_mode="Markdown")
    else:
        bot.reply_to(message, "❗ Kullanım: `/unban [id]`")

@bot.message_handler(commands=['panel'])
def quick_panel(message):
    if message.from_user.id != ADMIN_ID: return
    msg = (
        "📊 *SİSTEM ÖZETİ*\n"
        f"Üyeler: `{len(get_list(USER_FILE))}`\n"
        f"Yasaklılar: `{len(get_list(BAN_FILE))}`"
    )
    bot.reply_to(message, msg, parse_mode="Markdown")

@bot.message_handler(commands=['log'])
def get_log(message):
    if is_banned(message.from_user.id):
        bot.reply_to(message, "🚫 *Erişiminiz yasaklanmıştır.*", parse_mode="Markdown")
        return

    if message.from_user.id != ADMIN_ID:
        if not is_subscribed(message.from_user.id):
            bot.reply_to(message, "⛔ *ERİŞİM ENGELLENDİ!*\n\n@tekelarsiv ve @tekelchat kanallarına katılmalısınız.", parse_mode="Markdown")
            return

    command_text = message.text.split()
    if len(command_text) < 2:
        bot.reply_to(message, "❗ *Kullanım:* `/log siteadi`", parse_mode="Markdown")
        return

    site_name = command_text[1]
    status_msg = bot.send_message(message.chat.id, "💎 *Veriler Ayıklanıyor...*")

    try:
        response = requests.get(f"{BASE_URL}{site_name}", timeout=45)
        if response.status_code == 200:
            pure_data = extract_pure_logs(response.text)
            if not pure_data:
                bot.edit_message_text("❌ *Temiz Veri Bulunamadı.*", message.chat.id, status_msg.message_id)
                return

            file_name = f"@{site_name.upper()}_TEKELCRACK.txt"
            with open(file_name, "w", encoding="utf-8") as f: f.write(pure_data)

            caption = (
                "👑 *LOG ÇEKİMİ TAMAMLANDI* 👑\n"
                "────────────────────\n"
                "👤 *Admin:* `@tekelcrack` \n"
                "🌐 *Hedef:* `{}`\n"
                "🛡️ *Kanal:* `@tekelarsiv` \n"
                "────────────────────".format(site_name)
            )

            with open(file_name, "rb") as doc:
                bot.send_document(message.chat.id, doc, caption=caption, parse_mode="Markdown")
            
            bot.delete_message(message.chat.id, status_msg.message_id)
            os.remove(file_name)
        else:
            bot.edit_message_text("⚠️ *API Hatası.*", message.chat.id, status_msg.message_id)
    except Exception:
        bot.edit_message_text("⚠️ *İşlem Başarısız.*", message.chat.id, status_msg.message_id)

bot.infinity_polling()
