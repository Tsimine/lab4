from django.test import TestCase
from django.urls import reverse

from .models import Attempt, Choice, Question, Subject


class QuizTests(TestCase):
    def setUp(self):
        self.subject = Subject.objects.create(name="Тест")
        self.q1 = Question.objects.create(subject=self.subject, text="Q1")
        self.q1_ok = Choice.objects.create(question=self.q1, text="да", is_correct=True)
        self.q1_bad = Choice.objects.create(question=self.q1, text="нет")
        self.q2 = Question.objects.create(subject=self.subject, text="Q2")
        self.q2_ok = Choice.objects.create(question=self.q2, text="да", is_correct=True)

    def test_subject_list_ok(self):
        response = self.client.get(reverse("quiz:subject_list"))
        self.assertContains(response, "Тест")

    def test_quiz_page_ok(self):
        response = self.client.get(reverse("quiz:take_quiz", args=[self.subject.id]))
        self.assertEqual(response.status_code, 200)

    def test_all_correct(self):
        data = {f"q{self.q1.id}": self.q1_ok.id, f"q{self.q2.id}": self.q2_ok.id}
        self.client.post(reverse("quiz:take_quiz", args=[self.subject.id]), data)
        attempt = Attempt.objects.get()
        self.assertEqual((attempt.score, attempt.total), (2, 2))

    def test_wrong_and_unanswered(self):
        data = {f"q{self.q1.id}": self.q1_bad.id}
        self.client.post(reverse("quiz:take_quiz", args=[self.subject.id]), data)
        self.assertEqual(Attempt.objects.get().score, 0)

    def test_choice_from_other_question_not_counted(self):
        data = {f"q{self.q1.id}": self.q2_ok.id}
        self.client.post(reverse("quiz:take_quiz", args=[self.subject.id]), data)
        self.assertEqual(Attempt.objects.get().score, 0)

    def test_garbage_input_does_not_crash(self):
        data = {f"q{self.q1.id}": "abc' OR 1=1 --"}
        response = self.client.post(reverse("quiz:take_quiz", args=[self.subject.id]), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Attempt.objects.get().score, 0)

    def test_unknown_subject_404(self):
        self.assertEqual(self.client.get(reverse("quiz:take_quiz", args=[9999])).status_code, 404)

    def test_health(self):
        self.assertContains(self.client.get(reverse("quiz:health")), "ok")
