import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):

    initial = True

    # Удалили весь блок «dependencies = [...]»
    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Encounter',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('datetime', models.DateTimeField(auto_now_add=True, help_text='Дата и время создания визита')),
                ('trace_id', models.UUIDField(db_index=True, default=uuid.uuid4, editable=False, help_text='Уникальный идентификатор встречи')),
                ('notes', models.TextField(blank=True, help_text='Старый текстовый столбец notes (оставляем для совместимости)')),
                ('complaints', models.TextField(blank=True, help_text='Свободный текст жалоб пациента')),
                ('anamnesis', models.TextField(blank=True, help_text='Свободный текст анамнеза пациента')),
                ('symptom_triggers', models.JSONField(blank=True, default=list, help_text='Список trigger-слов (англ. + рус. леммы)', verbose_name='Триггеры симптомов')),
                ('status', models.CharField(choices=[('open', 'Открыт'), ('closed', 'Завершён'), ('cancelled', 'Отменён')], default='open', help_text='Текущий статус приёма', max_length=10)),
                ('feedback', models.TextField(blank=True, help_text='Отзыв врача для администраторов')),
                # Здесь оставляем связи, но без «dependency»
                ('clinic', models.ForeignKey(help_text='Клиника, где прошёл приём', on_delete=django.db.models.deletion.PROTECT, to='clinics.clinic')),
                ('health_worker', models.ForeignKey(help_text='Медработник, проводящий визит', on_delete=django.db.models.deletion.CASCADE, related_name='encounters', to='accounts.healthworkerprofile')),
                ('patient', models.ForeignKey(help_text='Пациент, участвующий во встрече', limit_choices_to={'role': 'PATIENT'}, on_delete=django.db.models.deletion.CASCADE, related_name='encounters', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='EncounterInstrumental',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Код исследования из recommendations.json', max_length=32)),
                ('label', models.CharField(help_text='Наименование исследования', max_length=128)),
                ('rubric_url', models.URLField(blank=True, help_text='Ссылка на рубрикатор')),
                ('encounter', models.ForeignKey(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='instr_studies', to='encounters.encounter')),
            ],
        ),
        migrations.CreateModel(
            name='EncounterSpecialistReferral',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Код специалиста из recommendations.json', max_length=32)),
                ('label', models.CharField(help_text='Название консультации', max_length=128)),
                ('rubric_url', models.URLField(blank=True, help_text='Ссылка на рубрикатор')),
                ('encounter', models.ForeignKey(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='spec_referrals', to='encounters.encounter')),
            ],
        ),
        migrations.CreateModel(
            name='EncounterTreatment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Код лечения из recommendations.json', max_length=32)),
                ('label', models.CharField(help_text='Название лечения', max_length=128)),
                ('comment', models.TextField(blank=True, help_text='Комментарий врача')),
                ('rubric_url', models.URLField(blank=True, help_text='Ссылка на рубрикатор')),
                ('encounter', models.ForeignKey(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='treatments', to='encounters.encounter')),
            ],
        ),
        migrations.CreateModel(
            name='MedicalAssignment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('description', models.TextField(help_text='Комментарий медицинского работника')),
                ('encounter', models.ForeignKey(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='assignments', to='encounters.encounter')),
            ],
        ),
        migrations.CreateModel(
            name='PrimaryExamination',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('temperature', models.DecimalField(decimal_places=1, help_text='Температура тела (°C)', max_digits=3)),
                ('blood_pressure', models.CharField(help_text="Артериальное давление, например '120/80'", max_length=7)),
                ('heart_rate', models.PositiveSmallIntegerField(help_text='Частота сердечных сокращений (уд/мин)')),
                ('general_condition', models.TextField(blank=True, help_text='Общее состояние')),
                ('skin', models.TextField(blank=True, help_text='Кожные покровы')),
                ('joints', models.TextField(blank=True, help_text='Суставы')),
                ('spine', models.TextField(blank=True, help_text='Позвоночник')),
                ('respiratory_system', models.TextField(blank=True, help_text='Органы дыхания')),
                ('heart', models.TextField(blank=True, help_text='Сердце')),
                ('abdomen', models.TextField(blank=True, help_text='Живот')),
                ('liver', models.TextField(blank=True, help_text='Печень')),
                ('urination', models.TextField(blank=True, help_text='Мочеиспускание')),
                ('kidneys', models.TextField(blank=True, help_text='Почки')),
                ('stool', models.TextField(blank=True, help_text='Стул')),
                ('encounter', models.OneToOneField(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='primary_exam', to='encounters.encounter')),
            ],
        ),
        migrations.CreateModel(
            name='EncounterDiagnosis',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Код диагноза из recommendations.json', max_length=16)),
                ('desc', models.CharField(help_text='Описание диагноза из recommendations.json', max_length=256)),
                ('confirmed', models.BooleanField(default=False, help_text='Подтверждён ли диагноз врачом')),
                ('encounter', models.ForeignKey(help_text='Связь с визитом', on_delete=django.db.models.deletion.CASCADE, related_name='diagnoses', to='encounters.encounter')),
            ],
            options={
                'unique_together': {('encounter', 'code')},
            },
        ),
    ]
