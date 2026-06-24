import logging

from telegram import Update

from telegram.ext import ContextTypes

from config import ADMIN_ID

from database import Database

from shop import CIGARETTES

from keyboards import buy_keyboard

db = Database()

logger = logging.getLogger(__name__)
async def ensure_registered(update: Update):

    user = update.effective_user

    return db.ensure_user(
        user.id,
        user.username,
        user.first_name
    )
async def start(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    user = await ensure_registered(update)

    text = f"""
🚬 به بازی اقتصاد سیگار خوش اومدی

💰 موجودی اولیه:
{user['balance']} چوق

📌 دستورات:
/buy
/smoke
/stat
/top
/help
"""

    await update.message.reply_text(text)
async def help_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    await ensure_registered(update)

    text = """
📖 راهنمای ربات

🛒 /buy
خرید پاکت سیگار

🚬 /smoke
کشیدن یک نخ سیگار

👤 /stat
نمایش پروفایل

🏆 /top
ثروتمندترین افراد

ℹ️ /help
نمایش راهنما
"""

    await update.message.reply_text(text)
async def buy_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    user = await ensure_registered(update)

    if user["cigarette_type"]:

        await update.message.reply_text(
            "❌ شما همین الان یک پاکت سیگار دارید."
        )

        return

    await update.message.reply_text(
        "🚬 یک برند انتخاب کن:",
        reply_markup=buy_keyboard()
    )
async def buy_callback(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    telegram_user = query.from_user

    user = db.ensure_user(
        telegram_user.id,
        telegram_user.username,
        telegram_user.first_name
    )

    if user["cigarette_type"]:

        await query.edit_message_text(
            "❌ شما از قبل یک پاکت دارید."
        )

        return

    key = query.data.replace("buy_", "")

    if key not in CIGARETTES:

        return

    item = CIGARETTES[key]

    if user["balance"] < item["price"]:

        await query.edit_message_text(
            "❌ موجودی شما کافی نیست."
        )

        return

    db.buy_pack(
        telegram_user.id,
        item["name"],
        item["count"],
        item["price"]
    )

    await query.edit_message_text(
        f"""
✅ خرید با موفقیت انجام شد

🚬 برند:
{item['name']}

📦 تعداد:
20 نخ

💰 هزینه:
{item['price']} چوق
"""
    )
async def stat_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    user = await ensure_registered(update)

    cigarette = user["cigarette_type"]

    if not cigarette:
        cigarette = "ندارد"

    text = f"""
👤 پروفایل بازیکن

🆔 نام:
{user['first_name']}

💰 موجودی:
{user['balance']} چوق

🚬 نوع سیگار:
{cigarette}

📦 سیگار باقی‌مانده:
{user['cigarettes_remaining']}

📊 تعداد کل مصرف:
{user['total_smoked']}
"""

    await update.message.reply_text(text)
async def top_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    await ensure_registered(update)

    users = db.get_top_users()

    text = "🏆 ثروتمندترین افراد\n\n"

    rank = 1

    for user in users:

        text += (
            f"{rank}. "
            f"{user['first_name']} "
            f"— "
            f"{user['balance']} چوق\n"
        )

        rank += 1

    await update.message.reply_text(text)
def is_admin(user_id):

    return user_id == ADMIN_ID
async def addmoney_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update.effective_user.id):

        await update.message.reply_text(
            "⛔ شما ادمین نیستید."
        )

        return

    try:

        target_user = int(context.args[0])

        amount = int(context.args[1])

    except Exception:

        await update.message.reply_text(
            "فرمت صحیح:\n/addmoney USER_ID AMOUNT"
        )

        return

    user = db.get_user(target_user)

    if not user:

        await update.message.reply_text(
            "❌ کاربر پیدا نشد."
        )

        return

    db.update_balance(
        target_user,
        amount
    )

    await update.message.reply_text(
        f"✅ {amount} چوق اضافه شد."
    )
async def removemoney_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update.effective_user.id):

        await update.message.reply_text(
            "⛔ شما ادمین نیستید."
        )

        return

    try:

        target_user = int(context.args[0])

        amount = int(context.args[1])

    except Exception:

        await update.message.reply_text(
            "فرمت صحیح:\n/removemoney USER_ID AMOUNT"
        )

        return

    user = db.get_user(target_user)

    if not user:

        await update.message.reply_text(
            "❌ کاربر پیدا نشد."
        )

        return

    db.update_balance(
        target_user,
        -amount
    )

    await update.message.reply_text(
        f"✅ {amount} چوق کم شد."
    )
async def error_handler(
        update,
        context
):

    logger.exception(
        "Error:",
        exc_info=context.error
    )
async def finish_smoking(context):

    data = context.job.data

    user_id = data["user_id"]
    chat_id = data["chat_id"]
    name = data["name"]

    user = db.get_user(user_id)

    if not user:
        return

    remaining = user["cigarettes_remaining"]

    text = (
        f"💨 سیگار تموم شد و {name} آهی کشید...\n"
        f"🚬 سیگار باقی‌مانده در پاکت: {remaining}"
    )

    if remaining <= 0:

        db.remove_pack(user_id)

        text += (
            "\n\n📦 پاکت شما خالی شد."
            "\n🛒 می‌توانید با /buy پاکت جدید بخرید."
        )

    await context.bot.send_message(
        chat_id=chat_id,
        text=text
    )
async def smoke_command(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    user = await ensure_registered(update)

    if not user["cigarette_type"]:

        await update.message.reply_text(
            "❌ شما هیچ پاکت سیگاری ندارید.\n"
            "از /buy استفاده کنید."
        )
        return

    if user["cigarettes_remaining"] <= 0:

        db.remove_pack(user["user_id"])

        await update.message.reply_text(
            "❌ پاکت شما خالی است."
        )
        return

    db.smoke_one(user["user_id"])

    db.log_smoke(
        user["user_id"],
        user["cigarette_type"]
    )

    await update.message.reply_text(
        f"🚬 {update.effective_user.first_name} "
        f"یک نخ سیگار روشن کرد..."
    )

    context.job_queue.run_once(
        finish_smoking,
        when=120,
        data={
            "user_id": user["user_id"],
            "chat_id": update.effective_chat.id,
            "name": update.effective_user.first_name
        }
    )
