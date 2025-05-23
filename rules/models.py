from django.db import models

class Rule(models.Model):
    """
    Описание одного правила для RuleEngine.
    Хранит условие (condition) в виде JSON, список ключевых слов триггеров и ссылку на Recommendation через actions.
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
        help_text="JSON-логика определения, напр. {'icd_code':'I10'}"
    )
    triggers = models.JSONField(
        blank=True,
        default=list,
        verbose_name="Триггеры анамнеза",
        help_text="Список слов/фраз, при наличии в анамнезе предложения диагноз"
    )
    actions = models.JSONField(
        verbose_name="Действия",
        help_text="Список ID Recommendation, напр. [3,7]"
    )
    version = models.PositiveIntegerField(
        default=1,
        verbose_name="Версия",
        help_text="Для трассировки изменений"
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
