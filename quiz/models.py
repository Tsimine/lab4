from django.db import models


class Subject(models.Model):
    name = models.CharField("Предмет", max_length=200, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Question(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField("Вопрос")
    explanation = models.TextField("Пояснение", blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.text[:60]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField("Вариант ответа", max_length=300)
    is_correct = models.BooleanField("Верный", default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.text


class Attempt(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def percent(self):
        return round(100 * self.score / self.total) if self.total else 0
