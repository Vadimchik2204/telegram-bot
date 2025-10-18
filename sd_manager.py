import requests
import time
import subprocess
import sys
import os

def check_sd_running(url="http://127.0.0.1:7860/", timeout=5):
    """Проверяет, запущен ли Stable Diffusion"""
    try:
        response = requests.get(f"{url}/sdapi/v1/options", timeout=timeout)
        return response.status_code == 200
    except (requests.ConnectionError, requests.Timeout):
        return False

def start_stable_diffusion(sd_path=None):
    """Запускает Stable Diffusion WebUI"""
    try:
        if sys.platform == "win32":  # Windows
            if sd_path and os.path.exists(sd_path):
                # Запуск из указанной папки
                bat_path = os.path.join(sd_path, "webui-user.bat")
                if os.path.exists(bat_path):
                    subprocess.Popen([bat_path], cwd=sd_path)
                    return True
            
            # Попробуем найти автоматически
            possible_paths = [
                r"C:\stable-diffusion-webui",
                r"D:\stable-diffusion-webui", 
                os.path.expanduser(r"~\stable-diffusion-webui"),
                os.getcwd()  # Текущая директория
            ]
            
            for path in possible_paths:
                bat_path = os.path.join(path, "webui-user.bat")
                if os.path.exists(bat_path):
                    subprocess.Popen([bat_path], cwd=path)
                    return True
        
        elif sys.platform == "darwin":  # macOS
            # Для macOS
            pass
            
        else:  # Linux
            # Для Linux
            pass
            
        return False
        
    except Exception as e:
        print(f"Ошибка запуска SD: {e}")
        return False

def wait_for_sd_start(url="http://127.0.0.1:7860/", max_wait=120):
    """Ожидает запуска Stable Diffusion"""
    print("⏳ Ожидаем запуск Stable Diffusion...")
    
    for i in range(max_wait // 5):
        if check_sd_running(url):
            print("✅ Stable Diffusion запущен!")
            return True
        
        print(f"⏳ Ожидание... ({i*5} сек)")
        time.sleep(5)
    
    print("❌ Stable Diffusion не запустился за отведенное время")
    return False

if __name__ == "__main__":
    start_stable_diffusion()