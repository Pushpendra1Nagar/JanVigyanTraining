from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.utils import timezone
from django.contrib import messages
from .models import *

def is_admin(user):
    return user.is_staff

def get_learner(user):
    try:
        return user.learner
    except:
        return None

# ─── AUTH ─────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'tracker/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

# ─── LEARNER DASHBOARD ────────────────────────────────────────
@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    learner = get_learner(request.user)
    if not learner:
        return redirect('login')
    modules = Module.objects.all()
    completions = {mc.module_id: mc for mc in learner.modulecompletion_set.all()}
    upcoming_sessions = ClassSession.objects.filter(date__gte=timezone.now().date()).order_by('date')[:3]
    recent_hw = learner.homeworksubmission_set.select_related('module').order_by('-submitted_at')[:3]
    recent_questions = Question.objects.order_by('-posted_at')[:5]
    unanswered = Question.objects.filter(learner=learner, is_answered=False).count()
    return render(request, 'tracker/dashboard.html', {
        'learner': learner,
        'modules': modules,
        'completions': completions,
        'upcoming_sessions': upcoming_sessions,
        'recent_hw': recent_hw,
        'recent_questions': recent_questions,
        'unanswered': unanswered,
        'progress': learner.progress_percent(),
        'attendance_pct': learner.attendance_percent(),
    })

# ─── MODULE DETAIL ────────────────────────────────────────────
@login_required
def module_detail(request, pk):
    module = get_object_or_404(Module, pk=pk)
    learner = get_learner(request.user)
    completion = None
    if learner:
        completion, _ = ModuleCompletion.objects.get_or_create(learner=learner, module=module)
    discussions = Discussion.objects.filter(module=module, parent=None).order_by('-posted_at')
    if request.method == 'POST' and learner:
        action = request.POST.get('action')
        if action == 'complete':
            completion.completed = True
            completion.completed_date = timezone.now().date()
            completion.save()
            messages.success(request, 'Module marked as complete!')
        elif action == 'discuss':
            msg = request.POST.get('message', '').strip()
            if msg:
                Discussion.objects.create(module=module, learner=learner, message=msg)
        return redirect('module_detail', pk=pk)
    return render(request, 'tracker/module_detail.html', {
        'module': module,
        'completion': completion,
        'discussions': discussions,
        'learner': learner,
    })

# ─── ATTENDANCE ───────────────────────────────────────────────
@login_required
def attendance(request):
    learner = get_learner(request.user)
    if not learner:
        return redirect('login')

    sessions = ClassSession.objects.select_related('module').order_by('date')

    # {session_id: Attendance object}
    attendance_map = {
        a.session_id: a
        for a in learner.attendance_set.select_related('session').all()
    }

    if request.method == 'POST':
        session_id = request.POST.get('session_id')
        status     = request.POST.get('status')
        reason     = request.POST.get('reason', '').strip()

        if not session_id or not status:
            messages.error(request, 'Invalid submission.')
            return redirect('attendance')

        session = get_object_or_404(ClassSession, pk=session_id)
        obj, _  = Attendance.objects.get_or_create(learner=learner, session=session)
        obj.status = status
        obj.reason = reason if status == 'absent' else ''
        obj.save()
        messages.success(request, 'Attendance saved!')
        return redirect('attendance')

    # Count present for stat card
    present_count = sum(
        1 for a in attendance_map.values() if a.status == 'present'
    )

    return render(request, 'tracker/attendance.html', {
        'learner'        : learner,
        'sessions'       : sessions,
        'attendance_map' : attendance_map,
        'present_count'  : present_count,   # ← NEW
    })

# ─── ADMIN ATTENDANCE ─────────────────────────────────────────
@login_required
@user_passes_test(is_admin)
def admin_attendance(request):
    sessions = ClassSession.objects.select_related('module').all()
    learners = Learner.objects.all()

    if request.method == 'POST':
        # Admin adding a new session
        ClassSession.objects.create(
            module_id=request.POST.get('module'),
            title=request.POST.get('title'),
            date=request.POST.get('date'),
            day_type=request.POST.get('day_type', 'friday'),
            meeting_link=request.POST.get('meeting_link', ''),
        )
        messages.success(request, 'Session added!')
        return redirect('admin_attendance')

    # Build attendance grid: session → {learner_id: attendance}
    grid = {}
    for s in sessions:
        grid[s.id] = {a.learner_id: a for a in s.attendance_set.all()}

    modules = Module.objects.all()
    return render(request, 'tracker/admin_attendance.html', {
        'sessions': sessions,
        'learners': learners,
        'grid': grid,
        'modules': modules,
    })

# ─── Q&A FORUM ────────────────────────────────────────────────
@login_required
def forum(request):
    learner = get_learner(request.user)
    module_id = request.GET.get('module', '')
    questions = Question.objects.select_related('learner', 'module').prefetch_related('answers')
    if module_id:
        questions = questions.filter(module_id=module_id)
    modules = Module.objects.all()
    return render(request, 'tracker/forum.html', {
        'questions': questions,
        'modules': modules,
        'selected_module': module_id,
        'learner': learner,
    })

@login_required
def ask_question(request):
    learner = get_learner(request.user)
    if not learner:
        return redirect('login')

    modules = Module.objects.all()

    if request.method == 'POST':
        title     = request.POST.get('title', '').strip()
        body      = request.POST.get('body', '').strip()
        module_id = request.POST.get('module', '').strip() or None

        # ── Validate ──────────────────────────────────────
        errors = []
        if not title:
            errors.append('Please enter a question title.')
        if not body:
            errors.append('Please enter the question details.')

        if errors:
            for e in errors:
                messages.error(request, e)
            # Re-render form with errors, don't lose input
            return render(request, 'tracker/ask_question.html', {
                'modules'      : modules,
                'learner'      : learner,
                'form_title'   : title,
                'form_body'    : body,
                'form_module'  : module_id,
            })

        # ── Save ──────────────────────────────────────────
        q = Question.objects.create(
            learner   = learner,
            module_id = module_id,
            title     = title,
            body      = body,
        )
        messages.success(request, '✅ Question posted successfully!')
        return redirect('question_detail', pk=q.pk)

    return render(request, 'tracker/ask_question.html', {
        'modules' : modules,
        'learner' : learner,
    })
@login_required
def question_detail(request, pk):
    question = get_object_or_404(Question, pk=pk)
    learner = get_learner(request.user)
    answers = question.answers.all()
    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        if body:
            is_mentor = request.user.is_staff
            Answer.objects.create(
                question=question,
                author=request.user,
                body=body,
                is_mentor_answer=is_mentor,
            )
            if is_mentor:
                question.is_answered = True
                question.save()
            messages.success(request, 'Answer posted!')
        return redirect('question_detail', pk=pk)
    return render(request, 'tracker/question_detail.html', {
        'question': question,
        'answers': answers,
        'learner': learner,
    })

# ─── HOMEWORK ─────────────────────────────────────────────────
@login_required
def homework(request):
    learner = get_learner(request.user)
    if not learner:
        return redirect('login')
    if request.method == 'POST':
        doc = request.FILES.get('document')
        video_url = request.POST.get('video_url', '').strip()
        sub_type = request.POST.get('submission_type')
        HomeworkSubmission.objects.create(
            learner=learner,
            module_id=request.POST.get('module'),
            submission_type=sub_type,
            title=request.POST.get('title'),
            notes=request.POST.get('notes', ''),
            document=doc,
            video_url=video_url,
        )
        messages.success(request, 'Homework submitted successfully!')
        return redirect('homework')

    submissions = learner.homeworksubmission_set.select_related('module').all()
    modules = Module.objects.all()
    return render(request, 'tracker/homework.html', {
        'learner': learner,
        'submissions': submissions,
        'modules': modules,
    })

@login_required
@user_passes_test(is_admin)
def admin_homework(request):
    module_id = request.GET.get('module', '')
    submissions = HomeworkSubmission.objects.select_related('learner', 'module').all()
    if module_id:
        submissions = submissions.filter(module_id=module_id)

    if request.method == 'POST':
        sub_id = request.POST.get('submission_id')
        sub = get_object_or_404(HomeworkSubmission, pk=sub_id)
        sub.mentor_feedback = request.POST.get('mentor_feedback', '')
        sub.mentor_rating = request.POST.get('mentor_rating') or None
        sub.reviewed_at = timezone.now()
        sub.reviewed_by = request.user
        sub.save()
        messages.success(request, 'Feedback saved!')
        return redirect('admin_homework')

    modules = Module.objects.all()
    return render(request, 'tracker/admin_homework.html', {
        'submissions': submissions,
        'modules': modules,
        'selected_module': module_id,
    })

# ─── SOCIAL POSTS ─────────────────────────────────────────────
@login_required
def my_posts(request):
    learner = get_learner(request.user)
    if not learner:
        return redirect('dashboard')
    if request.method == 'POST':
        SocialPost.objects.create(
            learner=learner,
            platform=request.POST.get('platform'),
            post_url=request.POST.get('post_url'),
            topic=request.POST.get('topic'),
            views=request.POST.get('views', 0) or 0,
            likes=request.POST.get('likes', 0) or 0,
            posted_date=request.POST.get('posted_date') or timezone.now().date(),
            module_id=request.POST.get('module') or None,
        )
        return redirect('my_posts')
    posts = learner.socialpost_set.order_by('-posted_date')
    modules = Module.objects.all()
    return render(request, 'tracker/my_posts.html', {'learner': learner, 'posts': posts, 'modules': modules})

# ─── ADMIN DASHBOARD ──────────────────────────────────────────
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    learners = Learner.objects.all()
    total = learners.count()
    active = learners.filter(status='active').count()
    completed = learners.filter(status='completed').count()
    dropped = learners.filter(status='dropped').count()
    paid = learners.filter(payment_done=True).count()
    by_city = learners.values('city').annotate(count=Count('id')).order_by('-count')[:10]
    avg_progress = sum(l.progress_percent() for l in learners) / total if total else 0
    total_posts = SocialPost.objects.count()
    total_hw = HomeworkSubmission.objects.count()
    pending_reviews = HomeworkSubmission.objects.filter(mentor_feedback='').count()
    unanswered_q = Question.objects.filter(is_answered=False).count()
    modules = Module.objects.annotate(
        completions=Count('modulecompletion', filter=Q(modulecompletion__completed=True))
    )
    return render(request, 'tracker/admin_dashboard.html', {
        'total': total, 'active': active, 'completed': completed,
        'dropped': dropped, 'paid': paid, 'learners': learners,
        'by_city': by_city, 'avg_progress': round(avg_progress),
        'total_posts': total_posts, 'modules': modules,
        'total_hw': total_hw, 'pending_reviews': pending_reviews,
        'unanswered_q': unanswered_q,
    })

@login_required
@user_passes_test(is_admin)
def learner_detail(request, pk):
    learner = get_object_or_404(Learner, pk=pk)
    completions = learner.modulecompletion_set.select_related('module').all()
    submissions = learner.homeworksubmission_set.select_related('module').all()
    posts = learner.socialpost_set.all()
    attendance_records = learner.attendance_set.select_related('session__module').all()
    if request.method == 'POST':
        learner.status = request.POST.get('status', learner.status)
        learner.payment_done = request.POST.get('payment_done') == 'on'
        learner.save()
        messages.success(request, 'Learner updated!')
        return redirect('learner_detail', pk=pk)
    return render(request, 'tracker/learner_detail.html', {
        'learner': learner, 'completions': completions,
        'submissions': submissions, 'posts': posts,
        'attendance_records': attendance_records,
    })

@login_required
@user_passes_test(is_admin)
def add_learner(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = email.split('@')[0]
        # ensure unique username
        base = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base}{counter}"
            counter += 1
        user = User.objects.create_user(username=username, email=email,
                                        password=request.POST.get('password') or 'janvigyan123')
        Learner.objects.create(
            user=user,
            name=request.POST.get('name'),
            email=email,
            phone=request.POST.get('phone', ''),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            background=request.POST.get('background'),
            language=request.POST.get('language', 'hindi'),
            organization=request.POST.get('organization', ''),
        )
        messages.success(request, f"Learner '{request.POST.get('name')}' added!")
        return redirect('admin_dashboard')
    return render(request, 'tracker/add_learner.html', {
        'backgrounds': BACKGROUND_CHOICES,
        'languages': LANGUAGE_CHOICES,
    })

@login_required
@user_passes_test(is_admin)
def manage_modules(request):
    if request.method == 'POST':
        Module.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            week_number=request.POST.get('week_number'),
            video_url=request.POST.get('video_url', ''),
            reading_material=request.POST.get('reading_material', ''),
            resources=request.POST.get('resources', ''),
        )
        messages.success(request, 'Module added!')
        return redirect('manage_modules')
    modules = Module.objects.all()
    return render(request, 'tracker/manage_modules.html', {'modules': modules})

@login_required
@user_passes_test(is_admin)
def showcase(request):
    posts = SocialPost.objects.select_related('learner').order_by('-views')[:20]
    return render(request, 'tracker/showcase.html', {'posts': posts})