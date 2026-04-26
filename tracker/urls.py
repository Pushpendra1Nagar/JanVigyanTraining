from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('explore/', views.explore, name='explore'),
    path('module/<int:pk>/', views.module_detail, name='module_detail'),
    path('my-posts/', views.my_posts, name='my_posts'),

    # Attendance
    path('attendance/', views.attendance, name='attendance'),

    # Forum / Q&A
    path('forum/', views.forum, name='forum'),
    path('forum/ask/', views.ask_question, name='ask_question'),
    path('forum/question/<int:pk>/', views.question_detail, name='question_detail'),

    # Homework
    path('homework/', views.homework, name='homework'),

    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/learner/<int:pk>/', views.learner_detail, name='learner_detail'),
    path('admin-panel/add-learner/', views.add_learner, name='add_learner'),
    path('admin-panel/modules/', views.manage_modules, name='manage_modules'),
    path('admin-panel/showcase/', views.showcase, name='showcase'),
    path('admin-panel/attendance/', views.admin_attendance, name='admin_attendance'),
    path('admin-panel/homework/', views.admin_homework, name='admin_homework'),
]