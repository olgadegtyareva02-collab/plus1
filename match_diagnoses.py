# match_diagnoses.py

import os
import sys

# ——————————————————————————————————————————————————
# 1) Инициализируем Django, чтобы можно было импортировать модели и утилиты
# ——————————————————————————————————————————————————
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "plus1.settings")
import django
django.setup()

# ——————————————————————————————————————————————————
# 2) Импортируем нужные функции и модели из вашего проекта
# ——————————————————————————————————————————————————
from encounters.models import Encounter
from rules.utils import extract_trigger_words_from_description
from rules.matcher import match_and_rank_by_triggers
from encounters.utils import load_recommendations


def main():
    # Скрипт ожидает вызов: python match_diagnoses.py <id_encounter>
    if len(sys.argv) < 2:
        print("Использование: python match_diagnoses.py <id_encounter>")
        sys.exit(1)

    # 1) Парсим ID встречи из аргумента
    try:
        encounter_id = int(sys.argv[1])
    except ValueError:
        print("Ошибка: параметр <id_encounter> должен быть числом.")
        sys.exit(1)

    # 2) Извлекаем сам объект Encounter из БД
    try:
        enc = Encounter.objects.get(id=encounter_id)
    except Encounter.DoesNotExist:
        print(f"Ошибка: Encounter с id={encounter_id} не найден.")
        sys.exit(1)

    # 3) Собираем список триггер-слов:
    trigger_words = enc.symptom_triggers or []
    if not trigger_words:
        # Если поле пустое (например, для старых записей), извлечём из complaints+anamnesis
        full_text = (enc.complaints or "") + "\n" + (enc.anamnesis or "")
        trigger_words = extract_trigger_words_from_description(full_text)

    if not trigger_words:
        print("В этом Encounter не обнаружены ни одного триггер-слова.")
        sys.exit(0)

    # 4) Загружаем мастер-данные из JSON (data/recommendations.json)
    try:
        recs = load_recommendations()
    except Exception as e:
        print(f"Не удалось загрузить recommendations.json: {e}")
        sys.exit(1)

    # 5) Сопоставляем триггеры → получаем [(icd_code, score), …], уже отсортированный
    matches = match_and_rank_by_triggers(trigger_words)

    if not matches:
        print("Для этого Encounter не найдено совпадающих диагнозов.")
        sys.exit(0)

    # 6) Печатаем результат в консоль
    print(f"Рекомендации для Encounter id={encounter_id} (отсортировано по убыванию совпадений):")
    print("-----------------------------------------------------------------------")
    for icd_code, score in matches:
        master = recs.get(icd_code, {})
        desc = master.get("desc", "")
        invest = master.get("invest", [])
        referrals = master.get("referrals", [])
        treatments = master.get("treatments", [])
        rubric = master.get("rubricator_url", "")

        print(f"ICD-код: {icd_code} ({desc})")
        print(f"  → Совпавших триггер-слов: {score}")
        if invest:
            print(f"    • Исследования: {', '.join(invest)}")
        if referrals:
            print(f"    • Направления: {', '.join(referrals)}")
        if treatments:
            print(f"    • Лечение: {', '.join(treatments)}")
        if rubric:
            print(f"    • Ссылка на протокол/рубрикатор: {rubric}")
        print("-----------------------------------------------------------------------")

if __name__ == "__main__":
    main()
