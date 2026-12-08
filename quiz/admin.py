from django.contrib import admin

from .models import Attempt, Choice, Question, Subject


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "subject")
    list_filter = ("subject",)
    inlines = [ChoiceInline]


admin.site.register(Subject)
admin.site.register(Attempt)
