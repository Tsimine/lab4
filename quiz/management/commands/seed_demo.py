from django.core.management.base import BaseCommand

from quiz.models import Choice, Question, Subject

DATA = {
    "Основы программирования": [
        ("Что такое переменная?", "Именованная область памяти для хранения значения.", [
            ("Именованная область памяти", True),
            ("Тип цикла", False),
            ("Название файла", False),
        ]),
        ("Какая сложность у бинарного поиска?", "Каждый шаг уменьшает диапазон вдвое.", [
            ("O(n)", False),
            ("O(log n)", True),
            ("O(n^2)", False),
        ]),
    ],
    "Базы данных": [
        ("Какой оператор SQL выбирает данные?", "SELECT читает строки из таблиц.", [
            ("INSERT", False),
            ("SELECT", True),
            ("DELETE", False),
        ]),
    ],
}


class Command(BaseCommand):
    help = "Добавляет демонстрационные предметы и вопросы (безопасно запускать повторно)"

    def handle(self, *args, **options):
        for subject_name, questions in DATA.items():
            subject, _ = Subject.objects.get_or_create(name=subject_name)
            for text, explanation, choices in questions:
                question, created = Question.objects.get_or_create(
                    subject=subject, text=text, defaults={"explanation": explanation}
                )
                if created:
                    Choice.objects.bulk_create(
                        Choice(question=question, text=t, is_correct=ok) for t, ok in choices
                    )
        self.stdout.write(self.style.SUCCESS("Демо-данные готовы"))
