import requests
import base64
import json
from PIL import Image
import io
import time
from tqdm import tqdm
import threading

def modeles(model,url):
    """Проверка и смена модели"""
    try:
        response = requests.get(f"{url}/sdapi/v1/options")
        response.raise_for_status()
        options = response.json()
        model_activ = options.get("sd_model_checkpoint", "Модель не найдена")
        
        if model == 1:
            target_model = "sd_xl_base_1.0"
        elif model == 2:
            target_model = "cyberrealisticPony_v125"
        elif model == 3:
            target_model = "hassakuXLIllustrious_v30"
        else:
            target_model = model_activ

        if target_model != model_activ:
            options_payload = {"sd_model_checkpoint": target_model}
            response = requests.post(url=f'{url}/sdapi/v1/options', json=options_payload)
            if response.status_code == 200:
                print(f"Модель заменена на {target_model}")
                return target_model
            else:
                print(f"Ошибка смены модели: {response.text}")
                return None
        else:
            print(f"Модель уже активна: {model_activ}")
            return None
            
    except Exception as e:
        print(f"Ошибка работы с моделью: {e}")
        return None
    
def generation(url,payload):
    """Основная функция генерации"""

    try:
        # Меняем модель если нужно (один вызов!)
        model_change_result = modeles(payload["model"], url)
        
        # Запускаем мониторинг прогресса в ОДНОМ потоке
        print("🔄Запуск генерации...")
    
        # Отправляем запрос на генерацию
        response = requests.post(url=f'{url}/sdapi/v1/txt2img', json=payload)
        response.raise_for_status()
        
        print("✅Сделано")
        # Обрабатываем результат
        result = response.json()
        
        if 'images' in result and len(result['images']) > 0:
            image_data = base64.b64decode(result['images'][0])
            image = Image.open(io.BytesIO(image_data))
            image.save("output.png")
            print("Изображение сохранено как output.png")
            return True
        else:
            print("Нет изображений в ответе.")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Таймаут запроса")
        return False
    except requests.exceptions.RequestException as e:
        print(f"Ошибка запроса: {e}")
        return False
    except Exception as e:
        print(f"Общая ошибка: {e}")
        return False

if __name__ == "__main__":
    url_real = "http://127.0.0.1:7860/"
    payload = {
        "prompt": "apple",
        "negative_prompt": "blurry, soft, fuzzy, out of focus, bad quality, low resolution, pixelated, jpeg artifacts, distorted, deformed, mutated, ugly, disfigured, cartoon, painting, drawing, illustration, 3D render, CGI, plastic, shiny, unrealistic, text, words, logo, watermark, signature, frame, border, people, hands, fingers, insect, worm, hole, rot, mould, dirty, grunge, overexposed, underexposed, oversaturated, dull, noisy, grain, smooth, lack of detail, two apples, multiple fruits, strange lighting, flat lighting",
        "steps": 10,
        "width": 512,
        "height": 512,
        "cfg_scale": 7,
        "model": 2
    }
    generation(url_real,payload)

    