import json
import os
import nltk
from rake_nltk import Rake
from nltk.corpus import stopwords
from docx import Document

# Попытка импортировать TF-IDF
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
except ImportError:
    TfidfVectorizer = None


def main():
    # 1) Загрузка ресурсов NLTK
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)

    # 2) Настройка RAKE
    rus_stop = stopwords.words('russian')
    rake = Rake(stopwords=rus_stop)

    # 3) Пути к файлам
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, 'data', 'recommendations.json')
    docx_path = os.path.join(base_dir, 'data', 'docx', 'diag_L12-0.docx')

    # 4) Проверка наличия файлов
    if not os.path.exists(json_path):
        print(f"⚠️ JSON-файл не найден: {json_path}")
        return
    if not os.path.exists(docx_path):
        print(f"⚠️ DOCX-файл не найден: {docx_path}")
        return

    # 5) Чтение DOCX и получение текста
    doc = Document(docx_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    if not paragraphs:
        print(f"⚠️ DOCX-файл пуст: {docx_path}")
        return
    full_text = ' '.join(paragraphs)

    # 6) Генерация кандидатов через RAKE
    rake.extract_keywords_from_sentences(paragraphs)
    candidates = rake.get_ranked_phrases()

    # 7) Дополнение TF-IDF, если доступно
    if TfidfVectorizer:
        tfidf = TfidfVectorizer(stop_words=rus_stop, ngram_range=(1,2), max_features=20)
        tfidf.fit([full_text])
        for term in tfidf.get_feature_names_out():
            if term not in candidates:
                candidates.append(term)

    # 8) Удаление упоминаний диагноза
    stop_patterns = ['пемфигоид', 'буллезный ']
    filtered = [ph for ph in candidates if not any(sp in ph.lower() for sp in stop_patterns)]

    # 9) Фильтрация по длине: фразы от 2 до 4 слов
    length_filtered = [ph for ph in filtered if 2 <= len(ph.split()) <= 4]

    # 10) Дедупликация по нижнему регистру
    seen = set(); prelim = []
    for ph in length_filtered:
        lw = ph.lower()
        if lw not in seen:
            seen.add(lw)
            prelim.append(ph)

    # 11) Ранжирование по symptom_keywords
    symptom_keywords = {'зуд','пруритус','пузырь','папула','эрозия','экскориация','напряжённый','плотный','никольского','уртикарный'}
    scored = [(ph, sum(1 for k in symptom_keywords if k in ph.lower())) for ph in prelim]
    scored.sort(key=lambda x: x[1], reverse=True)
    triggers = [ph for ph, score in scored][:10]

    # 12) Гарантированное включение ключевых симптом-слов
    required = ['поражение кожи', 'зуд', 'пузырь', 'папула', 'эрозия', 'экскориация']
    final_triggers = []
    # Сначала обязательные, если они есть в prelim
    for req in required:
        for ph in prelim:
            if req in ph.lower() and ph not in final_triggers:
                final_triggers.append(ph)
                break
    # Затем до 10 из отранжированного списока scored
    for ph in [ph for ph, _ in scored]:
        if ph not in final_triggers:
            final_triggers.append(ph)
        if len(final_triggers) >= 10:
            break
    triggers = final_triggers

    # 13) Обновление JSON
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    updated = False
    for diag in data:
        if diag.get('code') == 'L12.0':
            diag['triggers'] = triggers
            updated = True
            break
    if not updated:
        print(f"⚠️ Диагноз L12.0 не найден в {json_path}.")
        return

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ Триггер-слова для L12.0 обновлены: {triggers}")

if __name__ == '__main__':
    main()