# plus1/rules/matcher.py

from rules.models import Rule

def match_and_rank_by_triggers(trigger_list: list[str]) -> list[tuple[str, int]]:
    """
    Перебирает все Rule.active=True, сверяет rule.triggers с trigger_list,
    и возвращает список [(код_правила, число_совпадений), …] отсортированный по убыванию совпадений.
    """
    candidates: list[tuple[str, int]] = []
    trigger_set = set(trigger_list or [])

    # Выбираем все активные правила
    all_rules = Rule.objects.filter(active=True)

    for rule in all_rules:
        rule_triggers = set(rule.triggers or [])
        common = trigger_set.intersection(rule_triggers)
        if common:
            candidates.append((rule.code, len(common)))

    # Сортируем по убыванию совпадений
    candidates.sort(key=lambda pair: pair[1], reverse=True)
    return candidates
