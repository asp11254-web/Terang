from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = "7878233583:AAEAccnb0teLZz5CY9Q_4sgGFcNWxdIU7Jc"

# 🛍️ محصولات فروشگاه
products = {
    1: {"name": "نوارورزشی نازک", "price": 0, "stock": 0, "items_per_box": 1, "sheets_per_package": 1, "package_type": "عدد"},
    2: {"name": "دستمال مرطوب20×21 بدن کمپینگ و اسپورت", "price": 706510, "stock": 1, "items_per_box": 14, "sheets_per_package": 15, "package_type": "برگی"},
    3: {"name": "دستمال مرطوب 20×21 بدن کمپینگ و اسپورت", "price": 1125770, "stock": 1, "items_per_box": 10, "sheets_per_package": 50, "package_type": "برگی"},
    4: {"name": "دستمال مرطوب 15×20 دست و صورت", "price": 489118, "stock": 1, "items_per_box": 14, "sheets_per_package": 15, "package_type": "برگی"},
    5: {"name": "دستمال مرطوب 15×20 دست و صورت", "price": 648000, "stock": 1, "items_per_box": 12, "sheets_per_package": 50, "package_type": "برگی"},
    6: {"name": "دستمال500برگ اقتصادی", "price": 0, "stock": 0, "items_per_box": 1, "sheets_per_package": 500, "package_type": "برگی"}
}

# 🛒 محصولات خردفروش (فقط محصولات تکی)
retail_products = {
    
    7: {"name": "دستمال مرطوب 20×21 بدن (تکی)", "price": 55000, "stock": 2, "items_per_box": 14, "sheets_per_package": 15, "package_type": "برگی", "price_under_6": 55000},
    8: {"name": "دستمال مرطوب 20×21 اسپورت (تکی)", "price": 123500, "stock": 2, "items_per_box": 10, "sheets_per_package": 50, "package_type": "برگی", "price_under_6": 123500},

9: {"name": "دستمال مرطوب 15×20 دست و صورت (تکی)", "price": 39000, "stock": 2, "items_per_box": 14, "sheets_per_package": 15, "package_type": "برگی", "price_under_6": 39000},
    10: {"name": "دستمال مرطوب 15×20 دست و صورت(تکی)", "price": 59000, "stock": 2, "items_per_box": 12, "sheets_per_package": 50, "package_type": "برگی", "price_under_6": 59000}
}

def format_price(price):
    return f"{price:,} تومان"

def format_stock_info(product, is_retail=False):
    """فرمت‌بندی اطلاعات موجودی و تعداد در بسته"""
    if product['stock'] == 0:
        return "❌ ناموجود"
    
    if is_retail:
        # برای محصولات خردفروش همیشه "عدد" نمایش داده شود
        return f"📦 موجودی: {product['stock']} عدد"
    else:
        if product['items_per_box'] == 1:
            return f"📦 موجودی: {product['stock']} عدد"
        else:
            return f"📦 موجودی: {product['stock']} جعبه"

def get_product_details(product, is_retail=False):
    """ایجاد توضیحات کامل محصول"""
    stock_info = format_stock_info(product, is_retail)
    
    if product['stock'] == 0:
        return f"""📦 **{product['name']}**

💰 قیمت: {format_price(product['price'])}
{stock_info}"""
    
    if is_retail:
        # برای محصولات خردفروش همیشه اطلاعات خرید زیر ۶ عدد نمایش داده شود
        price_under_6 = product.get('price_under_6', 123500)
        
        if product['items_per_box'] == 1:
            return f"""🛒 **{product['name']}**

💰 قیمت هر عدد: {format_price(product['price'])}
💰 خرید زیر ۶ عدد: {format_price(price_under_6)}
📄 هر بسته {product['sheets_per_package']} {product['package_type']}
{stock_info}"""
        else:
            # برای محصولات خردفروش فقط قیمت خرید زیر ۶ عدد نمایش داده شود
            return f"""🛒 **{product['name']}**

💰 خرید زیر ۶ عدد: {format_price(price_under_6)}
🔢 تعداد در هر جعبه: {product['items_per_box']} عدد
📄 هر بسته {product['sheets_per_package']} {product['package_type']}
{stock_info}"""
    else:
        # محصولات عمده
        if product['items_per_box'] == 1:
            return f"""📦 **{product['name']}**

💰 قیمت: {format_price(product['price'])} برای هر عدد
{stock_info}"""
        else:
            # محاسبه قیمت تقریبی بر اساس تعداد آیتم‌ها در جعبه
            price_per_item = round(product['price'] / product['items_per_box'])
            
            return f"""📦 **{product['name']}**

💰 قیمت هر جعبه: {format_price(product['price'])}
🔢 تعداد در هر جعبه: {product['items_per_box']} عدد
📄 هر بسته {product['sheets_per_package']} {product['package_type']}
💵 قیمت تقریبی هر عدد: {format_price(price_per_item)}
{stock_info}"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📦 محصولات عمده", callback_data="show_products")],
        [InlineKeyboardButton("🛒 خردفروش", callback_data="show_retail")]
    ]
    
    await update.message.reply_text(
        "🛍️ به فروشگاه خوش آمدید!\n\n"
        "• 📦 **محصولات عمده**: خرید جعبه‌ای و عمده\n"
        "• 🛒 **خردفروش**: خرید تکی و تعداد کم",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = []
    for pid, product in products.items():
        # فقط نام و قیمت نمایش داده می‌شود
        btn_text = f"{product['name']} - {format_price(product['price'])}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"product_{pid}")])
    
    keyboard.append([InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="back_start")])
    
    await query.edit_message_text(
        "📦 **محصولات عمده**:\n\n"
        "خرید به صورت جعبه‌ای و عمده",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_retail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = []
    for pid, product in retail_products.items():
        # فقط نام و قیمت نمایش داده می‌شود
        btn_text = f"{product['name']} - {format_price(product['price'])}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"retail_{pid}")])
    
    keyboard.append([InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="back_start")])
    
    await query.edit_message_text(
        "🛒 **خردفروش**:\n\n"
        "خرید به صورت تکی و تعداد کم\n\n"
        "💰 **توجه**: برای خرید زیر ۶ عدد، قیمت مخصوص در نظر گرفته شده است",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "show_products":
        await show_products(update, context)
    elif data == "show_retail":
        await show_retail(update, context)
    elif data == "back_start":
        await start_callback(update, context)
    elif data.startswith("product_"):
        product_id = int(data.split("_")[1])
        product = products[product_id]
        
        # نمایش جزئیات کامل محصول با اطلاعات قیمت و تعداد
        message_text = get_product_details(product)
        
        await query.edit_message_text(
            message_text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 بازگشت به محصولات عمده", callback_data="show_products")],
                [InlineKeyboardButton("🏠 منوی اصلی", callback_data="back_start")]
            ])
        )
    elif data.startswith("retail_"):
        product_id = int(data.split("_")[1])
        product = retail_products[product_id]
        
        # نمایش جزئیات کامل محصول خردفروش
        message_text = get_product_details(product, is_retail=True)
        
        await query.edit_message_text(
            message_text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 بازگشت به خردفروش", callback_data="show_retail")],
                [InlineKeyboardButton("🏠 منوی اصلی", callback_data="back_start")]
            ])
        )

async def start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📦 محصولات عمده", callback_data="show_products")],
        [InlineKeyboardButton("🛒 خردفروش", callback_data="show_retail")]
    ]
    
    await query.edit_message_text(
        "🛍️ **منوی اصلی**:\n\n"
        "• 📦 **محصولات عمده**: خرید جعبه‌ای و عمده\n"
        "• 🛒 **خردفروش**: خرید تکی و تعداد کم",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def main():
    print("🤖 در حال راه‌اندازی ربات...")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callbacks))
    print("✅ ربات اجرا شد!")
    app.run_polling()

if __name__ == "__main__":
    main()
