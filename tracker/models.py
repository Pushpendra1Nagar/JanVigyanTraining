from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

BACKGROUND_CHOICES = [
    ('activist', 'Social Activist'),
    ('journalist', 'Citizen Journalist'),
    ('student', 'Student'),
    ('freelancer', 'Freelancer'),
    ('other', 'Other'),
]

LANGUAGE_CHOICES = [
    ('hindi', 'Hindi'),
    ('english', 'English'),
    ('both', 'Both'),
]

PLATFORM_CHOICES = [
    ('youtube', 'YouTube'),
    ('instagram', 'Instagram'),
    ('facebook', 'Facebook'),
    ('twitter', 'Twitter/X'),
    ('other', 'Other'),
]

STATUS_CHOICES = [
    ('active', 'Active'),
    ('at_risk', 'At Risk'),
    ('completed', 'Completed'),
    ('dropped', 'Dropped'),
]

ATTENDANCE_CHOICES = [
    ('present', 'Present'),
    ('absent', 'Absent'),
]

class Learner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    background = models.CharField(max_length=20, choices=BACKGROUND_CHOICES)
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='hindi')
    organization = models.CharField(max_length=200, blank=True)
    payment_done = models.BooleanField(default=False)
    payment_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    enrolled_date = models.DateField(default=timezone.now)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name

    def progress_percent(self):
        total = Module.objects.count()
        if total == 0:
            return 0
        done = self.modulecompletion_set.filter(completed=True).count()
        return round((done / total) * 100)

    def assignments_submitted(self):
        return self.homeworksubmission_set.count()

    def social_posts_count(self):
        return self.socialpost_set.count()

    def attendance_percent(self):
        total = ClassSession.objects.count()
        if total == 0:
            return 0
        present = self.attendance_set.filter(status='present').count()
        return round((present / total) * 100)


class Module(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    week_number = models.IntegerField()
    video_url = models.URLField(blank=True)
    reading_material = models.TextField(blank=True)
    resources = models.TextField(blank=True, help_text="Links/tools, one per line")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['week_number']

    def __str__(self):
        return f"Week {self.week_number}: {self.title}"


class ModuleCompletion(models.Model):
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_date = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ('learner', 'module')

    def __str__(self):
        return f"{self.learner.name} - {self.module.title}"


# ─── ATTENDANCE ───────────────────────────────────────────────
class ClassSession(models.Model):
    """Each Friday/Saturday class in the schedule"""
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='sessions')
    title = models.CharField(max_length=200)          # e.g. "Day 1 – Orientation"
    date = models.DateField()
    day_type = models.CharField(max_length=10, choices=[('friday','Friday'),('saturday','Saturday')], default='friday')
    meeting_link = models.URLField(blank=True)
    recording_link = models.URLField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f"{self.date} – {self.title}"


class Attendance(models.Model):
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    session = models.ForeignKey(ClassSession, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=ATTENDANCE_CHOICES, default='absent')
    reason = models.TextField(blank=True, help_text="Required if absent")
    marked_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('learner', 'session')

    def __str__(self):
        return f"{self.learner.name} – {self.session.title} – {self.status}"


# ─── Q&A FORUM ────────────────────────────────────────────────
class Question(models.Model):
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.SET_NULL, null=True, blank=True,
                               help_text="Leave blank for general questions")
    title = models.CharField(max_length=300)
    body = models.TextField()
    posted_at = models.DateTimeField(auto_now_add=True)
    is_answered = models.BooleanField(default=False)
    is_pinned = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_pinned', '-posted_at']

    def __str__(self):
        return self.title

    def answer_count(self):
        return self.answers.count()


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    posted_at = models.DateTimeField(auto_now_add=True)
    is_mentor_answer = models.BooleanField(default=False)

    class Meta:
        ordering = ['posted_at']

    def __str__(self):
        return f"Answer to: {self.question.title[:50]}"


# ─── HOMEWORK SUBMISSIONS ─────────────────────────────────────
class HomeworkSubmission(models.Model):
    TYPE_CHOICES = [
        ('script', 'Script / Document'),
        ('video', 'Video Link'),
        ('both', 'Script + Video'),
    ]

    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    submission_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200, help_text="Brief title of your submission")
    notes = models.TextField(blank=True, help_text="Any notes or context for your mentor")

    # Script / Document upload
    document = models.FileField(upload_to='homework/docs/', blank=True, null=True,
                                help_text="Upload .doc, .docx, or .pdf")

    # Video link
    video_url = models.URLField(blank=True, help_text="YouTube / Google Drive / any video link")

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Mentor review
    mentor_feedback = models.TextField(blank=True)
    mentor_rating = models.IntegerField(null=True, blank=True, choices=[(i, str(i)) for i in range(1, 6)])
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviews_given')

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.learner.name} – Week {self.module.week_number} – {self.title}"


# ─── EXISTING MODELS (kept) ───────────────────────────────────
class SocialPost(models.Model):
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    post_url = models.URLField()
    topic = models.CharField(max_length=200)
    views = models.IntegerField(default=0)
    likes = models.IntegerField(default=0)
    posted_date = models.DateField(default=timezone.now)
    module = models.ForeignKey(Module, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.learner.name} – {self.platform} – {self.topic}"


class Discussion(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    message = models.TextField()
    posted_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')

    def __str__(self):
        return f"{self.learner.name}: {self.message[:50]}"