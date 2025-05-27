#здесь все надо переделать сто раз
from encounters.utils import load_recommendations

class RuleEngine:
    """
    Движок правил на основе JSON-рекомендаций из encounters/utils.
    """
    def __init__(self):
        # Загружаем мастер-данные (кешируются)
        self.recs = load_recommendations()

    def get_recommendations_for_diagnosis(self, code):
        """
        Возвращает данные рекомендаций для заданного кода диагноза.
        """
        return self.recs.get(code, {})

    def recommend(self, encounter):
        """
        Формирует список рекомендаций для каждого диагноза встречи.
        """
        result = []
        for diag in encounter.diagnoses.all():
            master = self.recs.get(diag.code, {})
            result.append({
                'code': diag.code,
                'invest': master.get('invest', []),
                'referrals': master.get('referrals', []),
                'treatments': master.get('treatments', []),
                'rubricator_url': master.get('rubricator_url', ''),
            })
        return result
