from typing import Final
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, filters, MessageHandler

import sqlite3
from dotenv import load_dotenv
import os

load_dotenv()

from user import *
from debt import *

# Enter your code here.
TOKEN: Final = os.getenv("BOT_TOKEN")
print(f"TOKEN: {TOKEN}")
USERNAME: Final = os.getenv("BOT_USERNAME")

User = User()
Debt = Debt()

db_name = os.getenv("DATABASE_NAME", "db.sqlite3")
conn = sqlite3.connect(db_name) 
cur = conn.cursor()

USER_STATE = {}
USER_DATA = {}

# Commands
"""
    basic commands: 
        /start ==> create an account and say welcome
        /ad @username amount ==> add debt for @username with refred amount
        /cs id status ==> change debt with refred id status to new one
        /summary ==> summery of user debt and demands
        /report ==> a report for all sync users
"""

# Command functions
mani_keyborad = [
        [KeyboardButton("ریز حساب")],
        [KeyboardButton("حساب شخصی")],
        [KeyboardButton("افزودن مخاطب")],
        [KeyboardButton("افزودن بدهی")],
        [KeyboardButton("مدیریت بدهی")]
    ]

async def reset_keyboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ بازشگت به منوی اصلی"""
    global mani_keyborad
    reply_markup = ReplyKeyboardMarkup(mani_keyborad, resize_keyboard=True)
    await update.message.reply_text("بازگشت به منوی اصلی", reply_markup=reply_markup)
    return 

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global mani_keyborad

    reply_markup = ReplyKeyboardMarkup(mani_keyborad, resize_keyboard=True)

    user = User.get_username(update.message.chat.username)
    if user!= 0:    
        await update.message.reply_text(f"Hello {user[1]}", reply_markup=reply_markup)
    else:
        user = User.create(update.message.chat.username)
        await update.message.reply_text(f"Hello {user[1]}, welcome here.", reply_markup=reply_markup)
        
async def add_debt_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ افزودن  بدهی"""
    creditor_username = update.effective_user.username
    creditor = User.get_username(creditor_username)
    creditor_contact = [row[2] for row in User.get_contacts(creditor[0])]
    # Runing from comand
    if len(context.args) != 0:  
        debter = User.get_username(context.args[0].replace("@", ""))
        if len(context.args) > 1:
            amount = context.args[1]

            # Errors 
            if debter == creditor:
                await update.message.reply_text("طلب کار و بستان کار نمیتوانند یکی باشند")
                return
            if not debter[0] in creditor_contact:
                await update.message.reply_text("شخص مورد نظر عضو مخاطبین شما نیست")
                return
            
        else:
            await update.message.reply_text("وارد کردن مقدار بدهی اجباریست")
            return
    else:
        await update.message.reply_text("وارد کردن یوزر نیم اجباریست")
        return
    
    debt = Debt.add_debt(amount, debter[1], creditor[1])
    await update.message.reply_text(f"Your request commited\n ID: {debt[0]}\n Debter: {debt[2]}\n creditor: {debt[3]}\n amount: {debt[1]}\n state: {debt[4]}")
  
async def summery_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ ریز حساب"""
    # Check if command is running
    if update.message:
        credits = Debt.find_debt_id(User.get_username(update.message.chat.username)[1])
    # Check if ReplyButton is running
    else:
        chat_id = update.message.chat_id
        credits = Debt.find_debt_id(User.get_username(update.effective_user.username))

    debts_m = "Debts :\n"
    for row in credits:
        debts_m += f"ID: {row[0]} /Creditor: {row[3]} /Amount: {row[1]} /STATUS: {row[4]}\n\n"

    # What you have to pay
    debts = Debt.find_credit_id(User.get_username(update.effective_user.username)[1])
    credit_m = "Credits :\n"
    for row in debts:
        credit_m += f"ID: {row[0]} /Debter: {row[2]} /Amount: {row[1]} /STATUS: {row[4]}\n\n"
   
    if update.message:
        chat_id = update.message.chat_id
    else:
        chat_id = update.callback_query.from_user.id

    await context.bot.send_message(chat_id, f"{debts_m}\n\n{credit_m}")

async def change_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = Debt.change_status(context.args[0], context.args[1])
    await update.message.reply_text(msg)

async def accounting_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ حساب شخصی"""
    user1 = User.get_username(update.message.chat.username)
    if len(context.args) != 0:    
        user2 = User.get_username((context.args[0]).replace("@", ""))
        # Calculate result
        if user2:
            await update.message.reply_text(f"{user2[1]} should pay {Debt.calculate_result(user1[1], user2[1])} to {user1[1]}")
        else:
            await update.message.reply_text("User Not Found")
            return 0
    # No entry
    else:
        await update.message.reply_text("Enter a username please")
        return 0
        
async def add_contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ افزودن مخاطب"""
    user = User.get_username(update.effective_user.username)
    target_user = User.get_username(context.args[0].lower().replace("@", ""))

    if target_user != 0:
        User.create_contact(user[0], target_user[0])
        await update.message.reply_text("Done!")
    else:
        await update.message.reply_text("کاربر فوق یافت نشد")

# InlineButtons

async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboards = [
        [InlineKeyboardButton("ریز حساب", callback_data="summery")],
        [InlineKeyboardButton("حساب شخصی", callback_data="accounting")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboards)
    await update.message.reply_text("گزینه مورد نظر را انتخاب کنید", reply_markup=reply_markup)

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Run diffrent commands
    if query.data == "ریز حساب":
        await summery_command(update, context)
    elif query.data == "حساب شخصی":
        await query.message.chat.send_message("Hello world")

# ReplyButtons

async def reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    chat_id = update.message.chat.id
    user_id = update.effective_user.id
    user =  User.get_username(update.effective_user.username)  

    if text == "ریز حساب":
        await summery_command(update, context)
    elif text == "حساب شخصی":
        USER_STATE[user_id] = "personal_a"
        keyboard = [["بازگشت"]]
        for u in User.get_contacts(user[0]):
            keyboard.append([KeyboardButton(User.get_id(u[2])[1])])

        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await context.bot.send_message(chat_id, "شخص مد نظر را انتخاب کنید", reply_markup=reply_markup)
    elif text == "افزودن مخاطب":
        USER_STATE[user_id] = "sign_wu"
        await context.bot.send_message(chat_id, "یوزر نیم شخص مورد نظر را وارد کنید")
    elif text == "افزودن بدهی":
        USER_STATE[user_id] = "debt_wu"
        keyboard = [["بازگشت"]]
        for u in User.get_contacts(user[0]):
            keyboard.append([KeyboardButton(User.get_id(u[2])[1])])

        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text("شخص مد نظر را انتخاب کنید", reply_markup=reply_markup)
    elif text == "مدیریت بدهی":
        USER_STATE[user_id] = "ma"
        keyboard = [["بازگشت"]]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text("ایدی بدهی را وارد کنید", reply_markup=reply_markup)

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    chat_id = update.message.chat_id
    user_id = update.effective_user.id
    user = User.get_username(update.effective_user.username)  
    user_contact = [row[2] for row in contact.find_contacts(user[0])]  

    # add debt 
    if USER_STATE.get(user_id) == "debt_wu":
        if text == "بازگشت":
            USER_STATE.pop(user_id)
            await reset_keyboard(update, context)
            return
        else:
            # Normal submit user function
            USER_DATA["enter_user"] = User.get_username(text.lower().replace("@", ""))
            if USER_DATA.get("enter_user") != 0:
                if USER_DATA.get("enter_user")[0] in user_contact:
                    USER_STATE[user_id] = "debt_wa"
                    await context.bot.send_message(chat_id, "مقدار بدهی را وارد کنید")
                    return
                else:
                    await context.bot.send_message(chat_id, "شخص فوق در مخاطبین شما نیست")
                    return
            else:    
                await context.bot.send_message(chat_id, "شخص فوق در مخاطبین شما نیست")
                return
    
    elif USER_STATE.get(user_id) == "debt_wa":
        try:
            debt = Debt.add_debt(float(text), USER_DATA.get("enter_user")[1], user[1])
            USER_STATE.pop(user_id)
            USER_DATA.pop("enter_user")
            await context.bot.send_message(chat_id, f"Your request commited\n ID: {debt[0]}\n Debter: {debt[2]}\n creditor: {debt[3]}\n amount: {debt[1]}\n state: {debt[4]}")
            await reset_keyboard(update, context)
            return
        except:
            await context.bot.send_message(chat_id, "مقدار مد نظر را به صورت عدد بفرستید")
            return
    
    # add contact
    co_user = None
    if USER_STATE.get(user_id) == "sign_wu":
        co_user = User.get_username(text.lower().replace("@", ""))
        if co_user != 0:
            if not co_user[0] in user_contact:
                USER_STATE.pop(user_id)
                User.create_contact(user[0], co_user[0])
                await context.bot.send_message(chat_id, f"کاربر فوق به لیست مخاطبین شما اضافه شد\nUsername: {co_user[1]}")
                return
            else:
                USER_STATE.pop(user_id)
                await context.bot.send_message(chat_id, "کاربر در مخاطبین شما هست")
                return
        else:
            await context.bot.send_message(chat_id, f"کاربر یافت نشد")
            return

    # personal accounting
    ac_user = None
    if USER_STATE.get(user_id) == "personal_a":
        if text == "بازگشت":
            await reset_keyboard(update, context)
            return
        ac_user = User.get_username(text.lower().replace("@", ""))
        if ac_user[0] in user_contact:
            result = Debt.calculate_result(user[1], ac_user[1])
            USER_STATE.pop(user_id)
            await update.message.reply_text(f'بدهی شما به شخص فوق برابر {result} است')
            await reset_keyboard(update, context)
            return
        else:
            # Here should be some thing
            pass

    # Manage debts
    if USER_STATE.get(user_id) == "ma":
        if text == "بازگشت":
            await reset_keyboard(update, context)
            return
        else:
            try:
                debt = Debt.find_debt(int(text))
            except ValueError:
                await context.bot.send_message(chat_id, "ID باید به شکل یک عدد باشد")
            USER_DATA["enter_debt"] = debt
            if debt != 0:   
                keyboard = [["بازگشت"]]
                if debt[4] == "pending":
                    if debt[2] == user[1]:
                        keyboard.append(["تایید شده"])
                        keyboard.append(["رد شده"])
                    else:
                        await context.bot.send_message(chat_id, "شما توانایی ویرایش وضعیت این بدهی را ندارید")
                        await reset_keyboard(update, context)
                        return
                elif debt[4] == "confirmed":
                    if debt[3] == user[1]:
                        keyboard.append(["پرداخت شده"])
                    else:
                        await context.bot.send_message(chat_id, "شما توانایی ویرایش وضعیت این بدهی را ندارید")
                        await reset_keyboard(update, context)
                        return
                else:
                    await context.bot.send_message(chat_id, "بدهی فوق قابل تغیر نمی باشد")
                    return
                
                reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                USER_DATA[user_id] = debt
                USER_STATE[user_id] = "ca"
                await update.message.reply_text("یکی از گزینه های زیر را انتخاب کنید", reply_markup=reply_markup) 
            else:
                await context.bot.send_message(chat_id, "چنین بدهی وجود ندارد. دوباره تلاش کنید")
                
    elif USER_STATE.get(user_id) == "ca":
        if text == "بازگشت":
            await reset_keyboard(update, context)
            return
        elif text == "تایید شده":
            Debt.change_status(USER_DATA.get("enter_debt")[0], "confirmed")
            USER_STATE.pop(user_id)
            USER_DATA.pop("enter_debt")
            await context.bot.send_message(chat_id, "انجام شد")
            await reset_keyboard(update, context)
            return
        elif text == "زد شده":
            Debt.change_status(USER_DATA.get("enter_debt")[0], "rejected")
            USER_STATE.pop(user_id)
            USER_DATA.pop("enter_debt")
            await context.bot.send_message(chat_id, "انجام شد")
            await reset_keyboard(update, context)
            return
        elif text == "پرداخت شده":
            Debt.change_status(USER_DATA.get("enter_debt")[0], "payed")
            USER_STATE.pop(user_id)
            USER_DATA.pop("enter_debt")
            await context.bot.send_message(chat_id, "انجام شد")
            await reset_keyboard(update, context)
            return

        # Reset KeyBoard
    
    # Reset KeyBoard
    if text == "بازگشت":
        await reset_keyboard(update, context)
        return
      
# Handllers
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("ad", add_debt_command))
    app.add_handler(CommandHandler("report", summery_command))
    app.add_handler(CommandHandler('cs', start_command))
    app.add_handler(CommandHandler("r", accounting_command))
    app.add_handler(CommandHandler("ac", add_contact_command))
    app.add_handler(CommandHandler("menu", show_menu))
    
    app.add_handler(CallbackQueryHandler(handle_buttons))

    app.add_handler(MessageHandler(filters.Regex("^(حساب شخصی|مدیریت بدهی|افزودن مخاطب|ریز حساب|افزودن بدهی)$"), reply_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("Start Polling...")
    app.run_polling()


if __name__ == "__main__":
    main()