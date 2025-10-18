from sd_manager import check_sd_running, start_stable_diffusion, wait_for_sd_start
from gen_women import generation
import os
import sys
import requests
import subprocess
import logging
import time
import asyncio
import numpy
from dotenv import load_dotenv
from telegram.helpers import escape_markdown
from collections import deque
from translate import Translator
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputFile,
    InputMediaPhoto,
    Bot, 
    MenuButtonCommands
)
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

# Загрузка токена
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

SD_CONFIG = {
    "url": "http://127.0.0.1:7860/",
    "timeout": 10,
    "max_wait": 180,
    "auto_start": True,
    "sd_path": None
}

request_queue = deque()
processing = False

last_message_time = 0  # Время последнего сообщения
MESSAGE_COOLDOWN = 1.0  # 1 секунда между сообщениями

# Настройка логирования
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

#Запуск SD
async def check_and_start_sd_advanced():
    """Улучшенная проверка и запуск SD"""
    config = SD_CONFIG
    
    print("🔍 Проверяем состояние Stable Diffusion...")
    
    # Проверка соединения
    if check_sd_running(config["url"], config["timeout"]):
        print("✅ Stable Diffusion уже запущен и отвечает")
        return True
    
    if not config["auto_start"]:
        print("⚠️ Stable Diffusion не запущен (автозапуск отключен)")
        return False
    
    print("🚀 Пытаюсь автоматически запустить Stable Diffusion...")
    
    # Запуск
    start_success = start_stable_diffusion(config["sd_path"])
    
    if not start_success:
        print("❌ Не удалось запустить Stable Diffusion")
        print("Возможные причины:")
        print("1. Stable Diffusion не установлен")
        print("2. Неправильный путь в настройках")
        print("3. Отсутствуют права на запуск")
        return False
    
    # Ожидание запуска
    print(f"⏳ Ожидаем запуск (максимум {config['max_wait']} сек)...")
    sd_ready = wait_for_sd_start(config["url"], config["max_wait"])
    
    if sd_ready:
        print("🎉 Stable Diffusion успешно запущен!")
        return True
    else:
        print("❌ Не удалось дождаться запуска Stable Diffusion")
        print("Проверьте вручную: http://127.0.0.1:7860/")
        return False

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["payload"]={
        "prompt": "",
        "negative_prompt": "blurry, soft, fuzzy, out of focus, bad quality, low resolution, pixelated, jpeg artifacts, distorted, deformed, mutated, ugly, disfigured, cartoon, painting, drawing, illustration, 3D render, CGI, plastic, shiny, unrealistic, text, words, logo, watermark, signature, frame, border, people, hands, fingers, insect, worm, hole, rot, mould, dirty, grunge, overexposed, underexposed, oversaturated, dull, noisy, grain, smooth, lack of detail, two apples, multiple fruits, strange lighting, flat lighting",
        "steps": 10,
        "width": 512,
        "height": 512,
        "cfg_scale": 7,
        "model":1
    }
    context.user_data["raz"]="🌅 Квадрат 1:1"
    context.user_data["url"]="http://127.0.0.1:7860/"

    user = update.effective_user
    chat_id = update.message.chat_id
    logger.info(f"Start command by user_id: {user.id}, username: {user.username}")
    keyboard = [
        [InlineKeyboardButton("Перейти к генерации", callback_data="gen")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    with open("1.jpeg", "rb") as photo:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=photo,
            caption=f"""👋Привет, {user.first_name}!
            
Я - бот для генерации картинок!""",
            reply_markup=reply_markup
        )
    # await update.message.reply_text(f"Привет, {user.first_name}! Я твой первый бот!")

# Osnova
async def osnova(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    chat_id = query.message.chat_id
    context.user_data["awaiting_input"] = query.data
    await query.answer(text="OK")

    keyboard = [[InlineKeyboardButton("Вернться",callback_data="gen")]]

    Keyboard = [
        [InlineKeyboardButton("Промт",callback_data="prom"),InlineKeyboardButton("Негативный промт", callback_data="n_promt")],
        [InlineKeyboardButton("Модель для генерации",callback_data="model")],
        [InlineKeyboardButton("Качество",callback_data="kach"),InlineKeyboardButton("Размер",callback_data="raz")],
        [InlineKeyboardButton("Начать генерацию",callback_data="stable")]
    ]

    Keyboard_1 = [
        [InlineKeyboardButton("Общая модель",callback_data="общая модель_1"),InlineKeyboardButton("Реалистичная модель для людей",callback_data="реалистичная модель для людей_2")],
        [InlineKeyboardButton("Аниме модель",callback_data="аниме модель_3")],
        [InlineKeyboardButton("Вернуться",callback_data="gen")]
    ]

    Keyboard_2 = [
        [InlineKeyboardButton("5 - ужасное", callback_data="ужасное_05"),InlineKeyboardButton("10 - нормлаьное", callback_data="нормальное_10")],
        [InlineKeyboardButton("20 - хорошое", callback_data="хорошое_20"),InlineKeyboardButton("40 - отличное", callback_data="отличное_40")],
        [InlineKeyboardButton("Вернуться",callback_data="gen")]
    ]

    Keyboard_3 = [
        [InlineKeyboardButton("🖥 Панорама 16:9",callback_data="raz_16:9")],
        [InlineKeyboardButton("🌅 Квадрат 1:1",callback_data="raz_1:1")],
        [InlineKeyboardButton("📱 Портрет 9:16",callback_data="raz_9:16")],
        [InlineKeyboardButton("Вернться",callback_data="gen")]
    ]

    reply_markup = InlineKeyboardMarkup(Keyboard)
    reply_markup_model = InlineKeyboardMarkup(keyboard)
    reply_markup_1 = InlineKeyboardMarkup(Keyboard_1)
    reply_markup_2 = InlineKeyboardMarkup(Keyboard_2)
    reply_markup_3 = InlineKeyboardMarkup(Keyboard_3)

    if not "photo" in query.data:
        await query.delete_message()

    if query.data[:3] == "gen":
        if query.data[-3:] == "not":
            context.user_data["payload"]={
                "prompt": "",
                "negative_prompt": "blurry, soft, fuzzy, out of focus, bad quality, low resolution, pixelated, jpeg artifacts, distorted, deformed, mutated, ugly, disfigured, cartoon, painting, drawing, illustration, 3D render, CGI, plastic, shiny, unrealistic, text, words, logo, watermark, signature, frame, border, people, hands, fingers, insect, worm, hole, rot, mould, dirty, grunge, overexposed, underexposed, oversaturated, dull, noisy, grain, smooth, lack of detail, two apples, multiple fruits, strange lighting, flat lighting",
                "steps": 10,
                "width": 512,
                "height": 512,
                "cfg_scale": 7,
                "model":1
            }
            context.user_data["raz"]="🌅 Квадрат 1:1"

        if context.user_data["payload"]["model"] == 1:
            mod = "общая"
        elif context.user_data["payload"]["model"] == 2:
            mod = "реалистичная"
        else:
            mod = "аниме"

        with open("2.png","rb") as photo_1:
            await context.bot.send_photo(
                chat_id=chat_id,  # Важно: указываем chat_id
                photo=photo_1,
                caption=f"""
<b>Параметры генерации изображения</b>

Вы можете начать генерацию либо настроить дополнительные параметры:

<b>Промпт:</b>  {context.user_data["payload"]["prompt"] if len(context.user_data["payload"]["prompt"])<250 else context.user_data["payload"]["prompt"][:250]+"..." if context.user_data["payload"]["prompt"] else "..."}

<b>Количество шагов:</b>  {context.user_data["payload"]["steps"]}
<b>Соотношение сторон:</b>  {context.user_data["raz"]}
<b>Модель:</b>  {mod}
<b>Негативный промпт:</b>  {context.user_data["payload"]["negative_prompt"][499:] if len(context.user_data["payload"]["negative_prompt"][499:])<250 else context.user_data["payload"]["negative_prompt"][499:250+499]+"..." if context.user_data["payload"]["negative_prompt"][500:] else "..."}""",
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
        context.user_data["awaiting_input"] = None

    elif query.data == "prom":
        message_del = await context.bot.send_message(
            chat_id=chat_id,
            text="Напиши свой промт:",
            reply_markup=reply_markup_model
        )
        context.user_data["delete"] = message_del
    
    elif query.data == "n_promt":
        message_del = await context.bot.send_message(
            chat_id=chat_id,
            text="Напиши негативный промт:",
            reply_markup=reply_markup_model
        )
        context.user_data["delete"] = message_del
    
    elif query.data == "model":
        await context.bot.send_message(
            chat_id=chat_id,
            text="Выберите модель:",
            reply_markup=reply_markup_1
        )
    
    elif query.data == "общая модель_1" or query.data == "реалистичная модель для людей_2" or query.data == "аниме модель_3":
        context.user_data["payload"]["model"] = int(query.data[-1])
        await context.bot.send_message(
            chat_id = chat_id,
            text = f"Выбрана {query.data[:-2]}",
            reply_markup=reply_markup_model
        )

    elif query.data == "kach":
        await context.bot.send_message(
            chat_id=chat_id,
            text="""
Выберите количество шагов генерации (от количества шагов зависит качество, но от их уменьшения сокращается время ожидания)
P.S 20 самое то
""",
            reply_markup=reply_markup_2
        )

    elif query.data == "ужасное_05" or query.data == "нормальное_10" or query.data == "хорошое_20" or query.data == "отличное_40":
        context.user_data["payload"]["steps"] = int(query.data[-2:])
        await context.bot.send_message(
            chat_id=chat_id,
            text=f"Выбрано {query.data[:-3]}",
            reply_markup=reply_markup_model
        )

    elif query.data == "raz":
        await context.bot.send_message(
            chat_id=chat_id,
            text="""
Выберите соотношение сторон

Соотношение сторон в формате ширина к высоте""",
            reply_markup=reply_markup_3
        )
    
    elif query.data[:4] == "raz_":
        if query.data == "raz_16:9":
            context.user_data["payload"]["width"] = 1280
            context.user_data["payload"]["height"] = 720
            context.user_data["raz"] = "🖥 Панорама 16:9"
        elif query.data == "raz_1:1":
            context.user_data["payload"]["width"] = 512
            context.user_data["payload"]["height"] = 512
            context.user_data["raz"] = "🌅 Квадрат 1:1"
        elif query.data == "raz_9:16":
            context.user_data["payload"]["width"] = 720
            context.user_data["payload"]["height"] = 1280
            context.user_data["raz"] = "📱 Портрет 9:16"

        await context.bot.send_message(
            chat_id=chat_id,
            text=f"Вы выбрали {context.user_data["raz"]}",
            reply_markup=reply_markup_model
        )
    
    elif query.data == "stable":
        status_message = await context.bot.send_message(
            chat_id=chat_id,
            text="🔄 Генерация началась... Подождите немного"
        )

        await update_queue(update,context,status_message)

# Очередь
async def update_queue(update: Update, context: ContextTypes.DEFAULT_TYPE,status_message):
    user_id = update.effective_user.id
    
    # Добавляем в очередь
    request_queue.append((user_id,context.user_data["payload"],status_message))
    position = len(request_queue)
    print(request_queue)
    
    # Запускаем обработку если не запущена
    if not processing:
        asyncio.create_task(process_queue(context))

#Очередь два
async def process_queue(context: ContextTypes.DEFAULT_TYPE):
    global processing, last_message_time

    if processing or not request_queue:
        return

    processing = True

    try:
        while request_queue:
            user_id, payload, message = request_queue[0]

            curent_time = time.time()
            time_since_last = curent_time - last_message_time
            if time_since_last < MESSAGE_COOLDOWN:
                await asyncio.sleep(MESSAGE_COOLDOWN - time_since_last)
            

            # Обрабатываем запрос...
            await generate_with_progress(user_id, context, message, payload)
            
             # ✅ ОБНОВЛЯЕМ ВРЕМЯ ПОСЛЕ КАЖДОГО СООБЩЕНИЯ
            last_message_time = time.time()

            # Удаляем из очереди
            request_queue.popleft()  # ⚡ БЫСТРО удаляем с начала

            await asyncio.sleep(2) 
    finally:
        processing = False

#Генерация с картинкой
async def generate_with_progress(chat_id, context:ContextTypes.DEFAULT_TYPE , status_message, payload):
    """Генерация с анимированным прогресс-баром"""
    dots = 0
    max_dots = 3
    animation_active = True
    
    # Задача для анимации
    async def update_animation():
        nonlocal dots
        while animation_active:
            dots = (dots + 1) % (max_dots + 1)
            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=status_message.message_id,
                    text=f"🔄 Генерация{'...'[:dots]}"
                )
            except:
                break
            await asyncio.sleep(0.5)  # Быстрая анимация
    
    # Запускаем анимацию
    animation_task = asyncio.create_task(update_animation())
    
    try:
        print("Услышано!")
        # Запускаем генерацию
        success = await asyncio.to_thread(
            generation,
            context.user_data["url"],
            payload,
        )
        
        
        # Останавливаем анимацию
        animation_active = False
        await asyncio.sleep(0.1)  # Даем время остановиться
        
        if success:
            await asyncio.sleep(1.0)

            # Отправляем изображение
            with open("output.png", "rb") as photo:
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=photo,
                    caption="🎉 Ваше изображение готово!",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("Генерировать ещё раз",callback_data="gen_photo")],
                        [InlineKeyboardButton("Начать занового",callback_data="gen_photo_not")]
                    ])
                )
            
            # Удаляем статус сообщение
            await asyncio.sleep(0.1)
            await context.bot.delete_message(
                chat_id=chat_id,
                message_id=status_message.message_id
            )
        else:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=status_message.message_id,
                text="❌ Ошибка генерации. Попробуйте еще раз."
            )
            
    except Exception as e:
        logger.error(f"Ошибка генерации: {e}")
        animation_active = False
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=status_message.message_id,
                text=f"❌ Произошла ошибка: {str(e)}"
            )
        except:
            pass
    finally:
        # Гарантированно останавливаем анимацию
        animation_active = False
        animation_task.cancel()

#Ловилка
async def lov(update:Update, context: ContextTypes.DEFAULT_TYPE):
    action = context.user_data.get("awaiting_input")

    keyboard = [[InlineKeyboardButton("Вернться",callback_data="gen")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if not action:
        return
    
    user_input = update.message.text

    user_input_trans = await translator_3000(str(user_input))

    print(user_input_trans)

    message_del = context.user_data["delete"]
    await message_del.delete()
    context.user_data["delete"] = None


    if action == "prom":
        context.user_data["payload"]["prompt"] = user_input_trans
        await update.message.reply_text(f"Промт получен: {user_input if len(user_input)>500 else user_input+"..." if user_input else "..."}", reply_markup=reply_markup)

    elif action == "n_promt":
        context.user_data["payload"]["negative_prompt"] += user_input_trans
        await update.message.reply_text(f"Негативный промт получен: {user_input if len(user_input)>500 else user_input+"..." if user_input else "..."}", reply_markup=reply_markup)


    context.user_data["awaiting_input"] = None

# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = "Бот для генерации изображений. Используйте /start чтобы начать."
    await update.message.reply_text(help_text)

#Ручная проверка
async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статус Stable Diffusion"""
    sd_status = check_sd_running()
    
    if sd_status:
        try:
            # Получаем информацию о SD
            response = requests.get(f"{SD_CONFIG['url']}/sdapi/v1/options", timeout=5)
            data = response.json()
            model = data.get('sd_model_checkpoint', 'Неизвестно')
            
            await update.message.reply_text(
                f"✅ Stable Diffusion запущен\n"
                f"🗂 Модель: {model}\n"
                f"🌐 URL: {SD_CONFIG['url']}"
            )
        except:
            await update.message.reply_text(
                "✅ Stable Diffusion запущен\n"
                "⚠️ Не удалось получить детальную информацию"
            )
    else:
        keyboard = [[InlineKeyboardButton("🔄 Попробовать запустить", callback_data="start_sd")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "❌ Stable Diffusion не запущен\n"
            "Бот не может генерировать изображения",
            reply_markup=reply_markup
        )

#Кнопка
async def start_sd_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки запуска SD"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text("🔄 Пытаюсь запустить Stable Diffusion...")
    
    success = await check_and_start_sd_advanced()
    
    if success:
        await query.edit_message_text("✅ Stable Diffusion успешно запущен!")
    else:
        await query.edit_message_text(
            "❌ Не удалось запустить Stable Diffusion\n"
            "Запустите вручную и проверьте настройки"
        )

#Перевод
async def translator_3000(text, target_lang='en', max_retries=3):
    async def big_translator(translator:Translator,text:str):
        itog_text = ""
        for slovechki in text.split(","):
                if itog_text:
                    itog_text += ", "+translator.translate(slovechki)
                else:
                    itog_text += translator.translate(slovechki)

        return itog_text
    
    try:
        translator = Translator(to_lang=target_lang,from_lang="ru")
        return big_translator(translator,text,250)
    except Exception as e:
        logger.error(f"Ошибка перевода: {e}")
        return text
        # Возвращаем оригинальный текст
        await asyncio.sleep(1)  # Ждем перед повторной попыткой


# Обработка текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    logger.info(f"User {update.effective_user.id} writed {text}")
    await update.message.reply_text(f"Вы написали: {text}")
    
# Обработка ошибок
async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Ошибка: {context.error}")



def main():
    # Логи


    logger.info("Starting bot...")

    print("=" * 50)
    print("🤖 Запуск бота для генерации изображений")
    print("=" * 50)
    
    sd_ready = check_sd_running()
    
    if not sd_ready and SD_CONFIG["auto_start"]:
        print("⚠️ Stable Diffusion не запущен. Пытаюсь запустить...")
        start_success = start_stable_diffusion()
        if start_success:
            sd_ready = wait_for_sd_start()
    
    if not sd_ready:
        print("\n❌ ВНИМАНИЕ: Stable Diffusion не доступен!")
        print("Генерация изображений работать не будет!")
        print("Запустите вручную: webui-user.bat")
        print("Или проверьте настройки в коде\n")
    else:
        print("✅ Stable Diffusion готов к работе!")


    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # Добавляем обработчики
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler((CallbackQueryHandler(osnova)))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, lov))
    application.add_handler(CallbackQueryHandler(start_sd_callback, pattern="^start_sd$"))

    # Обработчик ошибок
    application.add_error_handler(error)

    # Запускаем бота
    print("Бот запущен...")
    application.run_polling(stop_signals=None)


if __name__ == "__main__":
    main()
