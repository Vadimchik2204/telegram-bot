# config.py
import os

# Настройки Stable Diffusion
SD_CONFIG = {
    "url": "http://127.0.0.1:7860/",
    "timeout": 10,
    "max_wait": 180,
    "auto_start": True,
    "sd_path": None,  # Например: r"C:\stable-diffusion-webui"
    
    # Альтернативные пути для поиска
    "possible_paths": [
        r"C:\stable-diffusion-webui",
        r"D:\stable-diffusion-webui",
        os.path.expanduser(r"~\stable-diffusion-webui"),
        os.path.join(os.getcwd(), "stable-diffusion-webui")
    ]
}

# Настройки бота
BOT_CONFIG = {
    "admin_id": 123456789,  # ID администратора для уведомлений
    "max_queue_size": 10,
    "generation_timeout": 300
}