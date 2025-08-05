from django.db import models

class Rule(models.Model):
    """
    Описание одного правила для RuleEngine.
    Хранит:
      - code            – уникальный строковый идентификатор правила (например, 'HYPERTENSION_BASIC')
      - name            – человеко-читаемое имя правила
      - description     – подробное пояснение, когда правило применяется
      - condition       – JSON-логика, например {'icd_code':'I10'}
      - snomed_code     – HPO код класса (HPO-ID), по которому будем вытаскивать связанные фенотипы (симптомы)
      - triggers        – список symptom-ключей (фраз), при наличии которых правило может сработать
      - actions         – список ID Recommendation, которые нужно применить
      - version         – версия правила (для учёта изменений)
      - active          – флаг активности (False → правило игнорируется)
      - created_at      – дата создания записи
      - updated_at      – дата последнего изменения записи
    """

    code = models.CharField(
        max_length=32,
        unique=True,
        verbose_name="Код правила",
        help_text="Уникальный идентификатор, например 'HYPERTENSION_BASIC'"
    )
    name = models.CharField(
        max_length=128,
        verbose_name="Название правила",
        help_text="Человеко-читаемое имя правила"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
        help_text="Подробное пояснение, когда правило применяется"
    )
    condition = models.JSONField(
        verbose_name="Условие",
        help_text="JSON-логика определения, например {'icd_code':'I10'}"
    )
    # ---------------------------------------
    # Поле snomed_code теперь хранит HPO-ID:
    # ---------------------------------------
    snomed_code = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="HPO код",
        help_text=(
            "HPO-ID концепта, например 'HP_0000819' для «Diabetes mellitus». "
            "Будет использоваться для получения связанных симптомов через BioPortal HOOM."
        )
    )
    triggers = models.JSONField(
        blank=True,
        default=list,
        verbose_name="Триггеры анамнеза",
        help_text="Список symptom-слов/фраз (низкий регистр), по которым правило сработает, если такие найдутся в анамнезе."
    )
    actions = models.JSONField(
        verbose_name="Действия",
        help_text="Список ID Recommendation, например [3,7], которые применяются при срабатывании правила"
    )
    version = models.PositiveIntegerField(
        default=1,
        verbose_name="Версия",
        help_text="Версия правила для отслеживания изменений"
    )
    active = models.BooleanField(
        default=True,
        verbose_name="Активно",
        help_text="Если False — правило игнорируется"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата последнего обновления"
    )

    class Meta:
        verbose_name = "Правило"
        verbose_name_plural = "Правила"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} (v{self.version})"
