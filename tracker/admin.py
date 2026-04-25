from django.contrib import admin
from .models import (Learner, Module, ModuleCompletion, ClassSession,
                     Attendance, Question, Answer, HomeworkSubmission,
                     SocialPost, Discussion)

@admin.register(Learner)
class LearnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'city', 'background', 'payment_done', 'status']
    list_filter = ['status', 'background', 'payment_done']
    search_fields = ['name', 'email', 'city']

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['week_number', 'title']
    ordering = ['week_number']

@admin.register(ClassSession)
class ClassSessionAdmin(admin.ModelAdmin):
    list_display = ['date', 'title', 'module', 'day_type']
    ordering = ['date']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['learner', 'session', 'status']
    list_filter = ['status']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['title', 'learner', 'module', 'is_answered', 'posted_at']
    list_filter = ['is_answered']

@admin.register(HomeworkSubmission)
class HomeworkSubmissionAdmin(admin.ModelAdmin):
    list_display = ['learner', 'module', 'title', 'submission_type', 'submitted_at', 'mentor_rating']
    list_filter = ['submission_type', 'module']

admin.site.register(ModuleCompletion)
admin.site.register(Answer)
admin.site.register(SocialPost)
admin.site.register(Discussion)