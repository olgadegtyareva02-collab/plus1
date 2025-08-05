from django.db import models


class Recommendation(models.Model):
    """
    Модель для хранения рекомендаций, считываемых из JSON:
      - icd10_code: код по МКБ-10
      - desc: описание на русском
      - invest: список исследований
      - referrals: список консультаций
      - treatments: список методов лечения
      - rubricator_url: ссылка на рубрикатор Минздрава
      - triggers: список ключевых слов для внутренней логики
    """

    icd10_code = models.CharField(
        max_length=10,
        verbose_name='МКБ-10 код',
        help_text='Код диагноза по МКБ-10'
    )
    desc = models.CharField(
        max_length=255,
        verbose_name='Описание',
        help_text='Краткое описание диагноза на русском'
    )
    invest = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Исследования',
        help_text='Список рекомендованных исследований'
    )
    referrals = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Консультации',
        help_text='Список рекомендованных консультаций'
    )
    treatments = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Лечение',
        help_text='Список рекомендованных методов лечения'
    )
    rubricator_url = models.URLField(
        max_length=500,
        verbose_name='URL рубрикатора',
        help_text='Ссылка на страницу с полными рекомендациями'
    )
    triggers = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Триггеры',
        help_text='Список ключевых слов для внутренней логики'
    )

    class Meta:
        verbose_name = 'Рекомендация'
        verbose_name_plural = 'Рекомендации'
        ordering = ['icd10_code']

    def __str__(self):
        return f"{self.icd10_code}: {self.desc}"
