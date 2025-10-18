from deep_translator import GoogleTranslator, MyMemoryTranslator

def smart_split(text: str, max_len: int = 500) -> list:
    """Оптимизированное разделение текста"""
    return [
        chunk.strip() for chunk in 
        text.replace(',', f',{"§"*max_len}').split(f'{"§"*max_len}')
        if chunk.strip()
    ]

def translation(text:str):
    translator = MyMemoryTranslator(source="ru-RU",target="en-GB")
    chunks = smart_split(text, 500)
    translations = [translator.translate(chunk) for chunk in chunks]
    return " ".join(translations)

if __name__=="__main__":
    text = input("Текст: ")
    print(translation(text))