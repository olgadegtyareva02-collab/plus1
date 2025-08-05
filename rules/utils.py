# rules/utils.py

import re

def extract_trigger_words_from_description(text: str) -> list[str]:
    """
    Из любого русского текста извлекает все «слова» (последовательности букв а–я, ё),
    приводит к lowercase, удаляет дубликаты и возвращает отсортированный список.

    Пример:
      text = "У пациента кашель, одышка и головокружение!"
      → ['головокружение', 'кашель', 'одышка', 'пациента', 'у']
    """
    if not text:
        return []

    # 1) Приводим весь текст к lowercase
    text_lower = text.lower()

    # 2) Находим все последовательности русских букв (а–я, ё)
    words = re.findall(r"[а-яё]+", text_lower)

    # 3) Убираем дубликаты и сортируем
    unique = sorted(set(words))

    return unique
