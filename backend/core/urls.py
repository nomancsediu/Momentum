from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import TokenRefreshView
from . import views
from . import auth_views as custom_auth

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    # Traditional auth views
    path('register/', custom_auth.register_view, name='register'),
    path('login/', custom_auth.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # JWT API endpoints
    path('api/auth/login/', custom_auth.login_api, name='api_login'),
    path('api/auth/register/', custom_auth.register_api, name='api_register'),
    path('api/auth/logout/', custom_auth.logout_api, name='api_logout'),
    path('api/auth/profile/', custom_auth.user_profile_api, name='api_user_profile'),
    path('api/auth/token/', custom_auth.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('ml-tracker/', views.ml_tracker, name='ml_tracker'),
    path('ml-tracker/module/<int:topic_id>/', views.ml_module_detail, name='ml_module_detail'),
    path('ml-tracker/resource/<int:resource_id>/', views.ml_resource_detail, name='ml_resource_detail'),
    path('toggle-ml-topic/<int:topic_id>/', views.toggle_ml_topic, name='toggle_ml_topic'),
    path('toggle-ml-resource/<int:resource_id>/', views.toggle_ml_resource, name='toggle_ml_resource'),
    
    path('leetcode/', views.leetcode_tracker, name='leetcode_tracker'),
    path('leetcode/topic/<int:topic_id>/', views.leetcode_topic_detail, name='leetcode_topic_detail'),
    path('leetcode/toggle/<int:problem_id>/', views.toggle_leetcode_problem, name='toggle_leetcode_problem'),
    
    path('development/', views.development_tracker, name='development_tracker'),
    path('development/topic/<int:topic_id>/', views.development_topic_detail, name='development_topic_detail'),
    path('development/resource/<int:resource_id>/', views.development_resource_detail, name='development_resource_detail'),
    path('toggle-development-topic/<int:topic_id>/', views.toggle_development_topic, name='toggle_development_topic'),
    path('toggle-development-resource/<int:resource_id>/', views.toggle_development_resource, name='toggle_development_resource'),
    

    path('certificates/', views.certificates, name='certificates'),
    
    # Generic quiz URLs for all tracks
    path('<str:track>/quiz/<int:quiz_id>/', views.quiz, name='quiz'),
    path('<str:track>/quiz/<int:quiz_id>/submit/', views.submit_quiz, name='submit_quiz'),
    path('<str:track>/certificate/<str:certificate_id>/', views.view_certificate_generic, name='view_certificate_generic'),
    
    path('notes/', views.notes, name='notes'),
    path('notes/create/', views.create_note, name='create_note'),
    path('notes/<int:note_id>/', views.note_detail, name='note_detail'),
    path('notes/<int:note_id>/edit/', views.edit_note, name='edit_note'),
    path('notes/<int:note_id>/save/', views.save_note, name='save_note'),
    path('notes/<int:note_id>/delete/', views.delete_note, name='delete_note'),
    path('public/note/<int:note_id>/', views.public_note, name='public_note'),
    path('profile/', views.profile, name='profile'),
    path('ai-assistant/', views.ai_assistant, name='ai_assistant'),
    path('ai-chat/', views.ai_chat, name='ai_chat'),
    
    path('goals/', views.goals, name='goals'),
    path('goals/create/', views.create_goal, name='create_goal'),
    path('goals/<int:goal_id>/delete/', views.delete_goal, name='delete_goal'),
    path('goals/<int:goal_id>/update-progress/', views.update_goal_progress, name='update_goal_progress'),
    
    # Admin URLs
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/topics/', views.admin_topics, name='admin_topics'),
    path('admin-panel/topics/add/', views.admin_add_topic, name='admin_add_topic'),
    path('admin-panel/topics/edit/<int:topic_id>/', views.admin_edit_topic, name='admin_edit_topic'),
    path('admin-panel/topics/delete/<int:topic_id>/', views.admin_delete_topic, name='admin_delete_topic'),
    path('admin-panel/resources/', views.admin_resources, name='admin_resources'),
    path('admin-panel/resources/add/', views.admin_add_resource, name='admin_add_resource'),
    path('admin-panel/resources/edit/<int:resource_id>/', views.admin_edit_resource, name='admin_edit_resource'),
    path('admin-panel/resources/delete/<int:resource_id>/', views.admin_delete_resource, name='admin_delete_resource'),
    path('admin-panel/problems/', views.admin_problems, name='admin_problems'),
    path('admin-panel/problems/add/', views.admin_add_problem, name='admin_add_problem'),
    path('admin-panel/problems/edit/<int:problem_id>/', views.admin_edit_problem, name='admin_edit_problem'),
    path('admin-panel/problems/delete/<int:problem_id>/', views.admin_delete_problem, name='admin_delete_problem'),
    
    path('subscription/', views.subscription, name='subscription'),
    path('payment/', views.payment, name='payment'),
]