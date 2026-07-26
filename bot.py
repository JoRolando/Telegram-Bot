import os
import logging
from datetime import datetime
from collections import Counter
import sqlite3

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from config import BOT_TOKEN, ADMIN_PIN  # your config file with these constants

# Logging config
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Files and constants
VILLAGE_NAME = "Lakshmipuram"
CATEGORIES = ["Garbage", "Streetlight", "Water", "Road", "Other"]

# Conversation states
ASK_CATEGORY, ASK_DESCRIPTION, ASK_ADMIN_PIN = range(3)



# Initialize SQLite files if missing
def init_db():
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        username TEXT,
        userid TEXT,
        area TEXT,
        complaint TEXT,
        category TEXT,
        timestamp TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        userid TEXT PRIMARY KEY
    )
    """)

    conn.commit()
    conn.close()

init_db()



# Save complaint to SQL
def save_complaint(fullname, username, user_id, area, complaint_text, category):
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO complaints (fullname, username, userid, area, complaint, category, timestamp, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (fullname, username, str(user_id), area, complaint_text, category, timestamp, "Pending"))

    conn.commit()
    cid = cursor.lastrowid
    conn.close()

    return cid

# Check admin
def is_admin(user_id):
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM admins WHERE userid=?", (str(user_id),))
    result = cursor.fetchone()

    conn.close()
    return result is not None

# Add admin user id
def add_admin(user_id):
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("INSERT OR IGNORE INTO admins (userid) VALUES (?)", (str(user_id),))

    conn.commit()
    conn.close()


# Start command handler
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📝 Submit Complaint", callback_data="submit")],
        [InlineKeyboardButton("📂 View Complaints", callback_data="view")],
        [InlineKeyboardButton("📍 Local Info", callback_data="local_info")],
        [InlineKeyboardButton("🛠 Admin Panel", callback_data="admin_panel")],
    ]
    if update.callback_query:
        await update.callback_query.message.reply_text(
            "Welcome! Choose an option:", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.message.reply_text(
            "Welcome! Choose an option:", reply_markup=InlineKeyboardMarkup(keyboard)
        )


# Handle main menu callbacks
async def main_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "submit":
        # Start submit complaint flow
        context.user_data.clear()
        context.user_data["area"] = VILLAGE_NAME
        keyboard = [[InlineKeyboardButton(cat, callback_data=f"category|{cat}")] for cat in CATEGORIES]
        await query.message.reply_text(
            "Select complaint category:", reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return ASK_CATEGORY

    elif data == "view":
        keyboard = [
            [
                InlineKeyboardButton("📋 All", callback_data="filter_all"),
                InlineKeyboardButton("⏳ Pending", callback_data="filter_pending"),
                InlineKeyboardButton("✅ Resolved", callback_data="filter_resolved"),
            ],
            [
                InlineKeyboardButton("🗑 Garbage", callback_data="cat_Garbage"),
                InlineKeyboardButton("💡 Streetlight", callback_data="cat_Streetlight"),
            ],
            [
                InlineKeyboardButton("💧 Water", callback_data="cat_Water"),
                InlineKeyboardButton("🛣 Road", callback_data="cat_Road"),
            ],
        ]

        await query.message.reply_text(
            "Choose filter:", reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return ConversationHandler.END

    elif data == "local_info":
        msg = (
            f"🏢 Panchayat: {VILLAGE_NAME} Panchayat Office\n"
            f"👤 Head: Mr. Ramesh Kumar\n"
            f"📞 Contact: +91-9876543210\n"
            f"📍 Address: Main Road, {VILLAGE_NAME}\n"
            f"🕒 Hours: Mon–Sat, 10:00 AM – 5:00 PM"
        )
        await query.message.reply_text(msg)
        return ConversationHandler.END
    
    elif data == "admin_panel":
        if not is_admin(query.from_user.id):
            await query.message.reply_text("Enter admin PIN:")
            context.user_data["awaiting_admin"] = True
            return ASK_ADMIN_PIN
        return await show_admin_panel(query.message)

    else:
        await query.message.reply_text("Unknown option selected.")
        return ConversationHandler.END


# Category selected in submit complaint
async def category_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if not data.startswith("category|"):
        return ConversationHandler.END
    category = data.split("|", 1)[1]
    context.user_data["category"] = category
    await query.message.reply_text(f"You selected *{category}*.\nPlease describe your complaint in detail:")
    return ASK_DESCRIPTION


#Admin Panel UI
async def show_admin_panel(message):
    keyboard = [
        [InlineKeyboardButton("📋 Pending Complaints", callback_data="admin_pending")],
        [InlineKeyboardButton("📊 Stats", callback_data="admin_stats")],
        [InlineKeyboardButton("📤 Export Data", callback_data="admin_export")],
    ]

    await message.reply_text(
        "🛠 Admin Panel:", reply_markup=InlineKeyboardMarkup(keyboard)
    )

#Filter handle
async def filter_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    if data == "filter_all":
        cursor.execute("SELECT * FROM complaints ORDER BY id DESC LIMIT 20")

    elif data == "filter_pending":
        cursor.execute("SELECT * FROM complaints WHERE status='Pending' ORDER BY id DESC LIMIT 20")

    elif data == "filter_resolved":
        cursor.execute("SELECT * FROM complaints WHERE status='Resolved' ORDER BY id DESC LIMIT 20")

    elif data.startswith("cat_"):
        category = data.split("_")[1]
        cursor.execute("SELECT * FROM complaints WHERE category=? ORDER BY id DESC LIMIT 20", (category,))

    else:
        conn.close()
        return

    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await query.message.reply_text("No complaints found.")
        return

    msg = ""
    for row in complaints:
        msg += (
            f"🆔 {row[0]} | 📍 {row[4]} | 🗂 {row[6]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n\n"
        )

    for i in range(0, len(msg), 3500):
        await query.message.reply_text(msg[i:i+3500])


# User sends complaint description text
async def complaint_description_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Please send a non-empty complaint description.")
        return ASK_DESCRIPTION

    user = update.message.from_user
    area = context.user_data.get("area", VILLAGE_NAME)
    category = context.user_data.get("category", "Other")

    cid = save_complaint(user.full_name or "", user.username or "", user.id, area, text, category)
    await update.message.reply_text(
        f"✅ Complaint submitted!\nComplaint ID: {cid}\nCategory: {category}\nArea: {area}"
    )
    context.user_data.clear()
    return ConversationHandler.END


# Admin PIN input handler
async def admin_pin_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pin = (update.message.text or "").strip()

    if pin != ADMIN_PIN:
        await update.message.reply_text("❌ Incorrect PIN.")
        return ConversationHandler.END

    add_admin(update.message.from_user.id)

    await update.message.reply_text("✅ Admin access granted.")

    # Show panel immediately
    fake_query = type("obj", (), {"message": update.message, "from_user": update.message.from_user})
    await show_admin_panel(update.message)

    return ConversationHandler.END

#Admin Panel Handlers
async def admin_panel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    if not is_admin(user_id):
        await query.message.reply_text("❌ Not authorized.")
        return

    if query.data == "admin_pending":
        conn = sqlite3.connect("complaints.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM complaints WHERE status='Pending' ORDER BY id DESC LIMIT 10")
        complaints = cursor.fetchall()
        conn.close()

        if not complaints:
            await query.message.reply_text("No pending complaints.")
            return

        for row in complaints:
            keyboard = [[InlineKeyboardButton("Resolve ✅", callback_data=f"resolve|{row[0]}")]]
            msg = (
                f"🆔 {row[0]} | 🗂 {row[6]} | 📍 {row[4]}\n"
                f"💬 {row[5]}\n"
                f"📅 {row[7]}"
            )
            await query.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data == "admin_stats":
        await admin_stats(update, context)

    elif query.data == "admin_export":
        await export_complaints(update, context)




# Cancel handler
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Operation cancelled.")
    context.user_data.clear()
    return ConversationHandler.END

# Command to check complaint status by ID
async def complaint_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /status <complaint_id>")
        return

    comp_id = context.args[0].strip()
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE id=?", (comp_id,))
    row = cursor.fetchone()

    conn.close()

    if row:
        msg = (
            f"🆔 Complaint ID: {row[0]}\n"
            f"👤 Name: {row[1]}\n"
            f"📍 Area: {row[4]}\n"
            f"🗂 Category: {row[6]}\n"
            f"💬 Complaint: {row[5]}\n"
            f"📅 Timestamp: {row[7]}\n"
            f"📌 Status: {row[8]}"
        )
        await update.message.reply_text(msg)
    else:
        await update.message.reply_text("❌ Complaint not found.")

# Command to view user's own complaints
async def my_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE userid=? ORDER BY id DESC", (user_id,))
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text("You haven't submitted any complaints yet.")
        return

    messages = []
    for row in complaints:
        messages.append(
            f"🆔 {row[0]} | 🗂 {row[6]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n"
        )

    full_msg = "\n".join(messages)
    for i in range(0, len(full_msg), 3500):
        await update.message.reply_text(full_msg[i:i+3500])

# Show complaints filtered by status
async def filter_by_status(update: Update, context: ContextTypes.DEFAULT_TYPE, status: str):
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE status=? ORDER BY id DESC", (status,))
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text(f"No {status} complaints found.")
        return

    messages = []
    for row in complaints:
        messages.append(
            f"🆔 {row[0]} | 📍 {row[4]} | 🗂 {row[6]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n"
        )

    full_msg = "\n".join(messages)
    for i in range(0, len(full_msg), 3500):
        await update.message.reply_text(full_msg[i:i+3500])
    
async def pending_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await filter_by_status(update, context, "Pending")


async def resolved_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await filter_by_status(update, context, "Resolved")




#search the complaints
async def search_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /search <keyword>")
        return

    keyword = " ".join(context.args)

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    query = """
    SELECT * FROM complaints
    WHERE complaint LIKE ? OR category LIKE ?
    ORDER BY id DESC
    LIMIT 20
    """

    cursor.execute(query, (f"%{keyword}%", f"%{keyword}%"))
    results = cursor.fetchall()
    conn.close()

    if not results:
        await update.message.reply_text("❌ No matching complaints found.")
        return

    messages = []
    for row in results:
        messages.append(
            f"🆔 {row[0]} | 📍 {row[4]} | 🗂 {row[6]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n"
        )

    full_msg = "\n".join(messages)

    for i in range(0, len(full_msg), 3500):
        await update.message.reply_text(full_msg[i:i+3500])




# Show complaints filtered by category
async def filter_by_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /category <name>")
        return

    category = " ".join(context.args)

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE category=? ORDER BY id DESC", (category,))
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text("No complaints found.")
        return

    messages = []
    for row in complaints:
        messages.append(
            f"🆔 {row[0]} | 📍 {row[4]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n"
        )

    full_msg = "\n".join(messages)
    for i in range(0, len(full_msg), 3500):
        await update.message.reply_text(full_msg[i:i+3500])

async def show_pending_complaints_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if not is_admin(user_id):
        await update.message.reply_text("❌ Not authorized.")
        return

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE status='Pending' ORDER BY id DESC LIMIT 10")
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text("No pending complaints.")
        return

    for row in complaints:
        keyboard = [[InlineKeyboardButton("Resolve ✅", callback_data=f"resolve|{row[0]}")]]
        msg = (
            f"🆔 {row[0]} | 🗂 {row[6]} | 📍 {row[4]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]}"
        )
        await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

async def resolve_button_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    comp_id = data.split("|")[1]

    user_id = query.from_user.id
    if not is_admin(user_id):
        await query.message.reply_text("❌ Not authorized.")
        return

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints WHERE id=?", (comp_id,))
    row = cursor.fetchone()

    if not row:
        await query.message.reply_text("❌ Complaint not found.")
        conn.close()
        return

    if row[8] == "Resolved":
        await query.answer("Already resolved.", show_alert=True)
        conn.close()
        return

    cursor.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (comp_id,))
    conn.commit()
    conn.close()

    await query.edit_message_text(
        f"✅ Complaint ID {comp_id} resolved.\n\n"
        f"🗂 {row[6]}\n"
        f"💬 {row[5]}"
    )

    # notify user
    try:
        await context.bot.send_message(
            chat_id=int(row[3]),
            text=f"✅ Your complaint ID {comp_id} has been resolved!"
        )
    except Exception as e:
        logger.warning(e)
    

async def export_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.message.from_user.id):
        await update.message.reply_text("❌ Not authorized.")
        return

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await update.message.reply_text("No complaints found.")
        return

    file_name = "complaints_export.csv"

    with open(file_name, "w", encoding="utf-8") as f:
        f.write("ID,FullName,Username,UserID,Area,Complaint,Category,Timestamp,Status\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")

    with open(file_name, "rb") as f:
        await context.bot.send_document(chat_id=update.message.from_user.id, document=f)

    os.remove(file_name)



async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.message.from_user.id):
        await update.message.reply_text("❌ Not authorized.")
        return

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints")
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text("No complaints recorded yet.")
        return

    total = len(complaints)
    pending = sum(1 for c in complaints if c[8] == "Pending")
    resolved = sum(1 for c in complaints if c[8] == "Resolved")

    category_counts = Counter(c[6] for c in complaints)

    msg = f"📊 Stats:\nTotal: {total}\nPending: {pending}\nResolved: {resolved}\n\n"

    for cat, count in category_counts.items():
        msg += f"{cat}: {count}\n"

    await update.message.reply_text(msg)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            
            CallbackQueryHandler(main_menu_handler, pattern="^(submit|view|local_info|resolve)$"),
        ],
        states={
            ASK_CATEGORY: [CallbackQueryHandler(category_selected, pattern="^category\\|")],
            ASK_DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, complaint_description_received)],
            ASK_ADMIN_PIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_pin_received)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )

    app.add_handler(conv_handler)
    # Allow /view and /start as commands outside conversation
    app.add_handler(CommandHandler("view", view_complaints))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", complaint_status))
    app.add_handler(CommandHandler("mycomplaints", my_complaints))
    app.add_handler(CommandHandler("pending", pending_complaints))
    app.add_handler(CommandHandler("resolved", resolved_complaints))
    app.add_handler(CommandHandler("category", filter_by_category))
    app.add_handler(CommandHandler("pending_admin", show_pending_complaints_admin))
    app.add_handler(CallbackQueryHandler(resolve_button_clicked, pattern="^resolve\\|"))
    app.add_handler(CommandHandler("export", export_complaints))
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("search", search_complaints))
    app.add_handler(CallbackQueryHandler(filter_handler, pattern="^(filter_|cat_)"))
    app.add_handler(CallbackQueryHandler(main_menu_handler, pattern="^(submit|view|local_info|resolve|admin_panel)$"),)






    logger.info("Bot started.")
    app.run_polling()


# Extra command to view complaints without conversation (optional)
async def view_complaints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints ORDER BY id DESC LIMIT 20")
    complaints = cursor.fetchall()
    conn.close()

    if not complaints:
        await update.message.reply_text("No complaints found.")
        return

    messages = []
    for row in complaints:
        messages.append(
            f"🆔 {row[0]} | 📍 {row[4]} | 🗂 {row[6]}\n"
            f"💬 {row[5]}\n"
            f"📅 {row[7]} | 📌 {row[8]}\n"
        )

    full_msg = "\n".join(messages)
    for i in range(0, len(full_msg), 3500):
        await update.message.reply_text(full_msg[i:i+3500])
        
if __name__ == "__main__":
    main()
