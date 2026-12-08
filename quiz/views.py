import logging

from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .models import Attempt, Subject

logger = logging.getLogger(__name__)


def health(request):
    return HttpResponse("ok")


def subject_list(request):
    subjects = Subject.objects.annotate(question_count=Count("questions"))
    return render(request, "quiz/subject_list.html", {"subjects": subjects})


@require_http_methods(["GET", "POST"])
def take_quiz(request, subject_id):
    subject = get_object_or_404(Subject, pk=subject_id)
    questions = list(subject.questions.prefetch_related("choices"))

    if request.method == "POST":
        score = 0
        for question in questions:
            raw = request.POST.get(f"q{question.id}", "")
            if not raw.isdigit():
                continue  # вопрос без ответа считается неверным
            selected_id = int(raw)
            # Выбор засчитывается только если он принадлежит этому вопросу
            if any(c.id == selected_id and c.is_correct for c in question.choices.all()):
                score += 1
        attempt = Attempt.objects.create(subject=subject, score=score, total=len(questions))
        logger.info("Attempt %s saved: %s/%s", attempt.pk, score, len(questions))
        return redirect("quiz:result", attempt_id=attempt.pk)

    return render(request, "quiz/quiz.html", {"subject": subject, "questions": questions})


def result(request, attempt_id):
    attempt = get_object_or_404(Attempt.objects.select_related("subject"), pk=attempt_id)
    return render(request, "quiz/result.html", {"attempt": attempt})
