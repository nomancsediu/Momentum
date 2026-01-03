from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import models

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from .models import MLTopic, MLResource, MLTopicProgress, MLResourceProgress, LeetCodeTopic, LeetCodeProblem, LeetCodeProblemProgress, Note, UserProfile, DevelopmentTopic, DevelopmentResource, DevelopmentTopicProgress, DevelopmentResourceProgress, MLQuiz, MLQuizQuestion, MLQuizAttempt, MLCertificate, DevelopmentQuiz, DevelopmentQuizQuestion, DevelopmentQuizAttempt, DevelopmentCertificate, LeetCodeQuiz, LeetCodeQuizQuestion, LeetCodeQuizAttempt, LeetCodeCertificate, ActivityLog, Goal
import json
import google.generativeai as genai
from django.conf import settings

def log_activity(user, activity_type, item_id):
    """Log user activity for heatmap tracking - only once per item per day"""
    today = timezone.now().date()
    ActivityLog.objects.get_or_create(
        user=user,
        activity_type=activity_type,
        item_id=item_id,
        activity_date=today
    )
    
    # Update related goals
    update_user_goals(user, activity_type)

def update_user_goals(user, activity_type):
    """Update user goals based on completed activity"""
    from .models import Goal
    
    # Map activity types to goal categories
    category_mapping = {
        'ml_topic': 'ml_topics',
        'ml_resource': 'ml_topics',
        'leetcode': 'leetcode', 
        'dev_topic': 'dev_topics',
        'dev_resource': 'dev_topics',
        'note': 'notes'
    }
    
    # Update goals for the specific category
    if activity_type in category_mapping:
        category = category_mapping[activity_type]
        goals = Goal.objects.filter(user=user, category=category, is_achieved=False)
        for goal in goals:
            goal.update_progress()
    
    # Also update activity-based goals
    activity_goals = Goal.objects.filter(user=user, category='activities', is_achieved=False)
    for goal in activity_goals:
        goal.update_progress()

@login_required
def dashboard(request):
    from datetime import datetime, timedelta
    from collections import defaultdict
    import pytz
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    ml_topics = MLTopic.objects.all()
    dev_topics = DevelopmentTopic.objects.all()

    # Get recent solved problems for this user
    recent_solved = LeetCodeProblemProgress.objects.filter(
        user=request.user, 
        solved_date__isnull=False
    ).order_by('-solved_date')[:6]
    leetcode_problems = [progress.problem for progress in recent_solved]
    notes = Note.objects.filter(user=request.user).order_by('-updated_at')[:5]
    
    # Calculate learning streak
    today = timezone.now().date()
    streak = 0
    current_date = today
    
    # Get all user activities ordered by date
    user_activities = ActivityLog.objects.filter(user=request.user).values_list('activity_date', flat=True).distinct().order_by('-activity_date')
    activity_dates = set(user_activities)
    
    # Calculate consecutive days from today backwards
    while current_date in activity_dates:
        streak += 1
        current_date -= timedelta(days=1)
    
    # Update user profile streak
    profile.learning_streak = streak
    profile.save()
    
    # Generate heatmap data for last 365 days
    end_date = today
    start_date = end_date - timedelta(days=364)
    activity_count = defaultdict(int)
    
    # Get activity logs for heatmap (more efficient)
    activity_logs = ActivityLog.objects.filter(
        user=request.user,
        activity_date__gte=start_date
    ).values('activity_date').annotate(count=models.Count('id'))
    
    for log in activity_logs:
        activity_count[log['activity_date']] = log['count']
    
    # Generate monthly heatmap data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_heatmap = []
    total_activities = sum(activity_count.values())
    
    for month_idx in range(12):
        month_name = months[month_idx]
        month_days = []
        
        # Get days for this month in current year
        year = today.year
        month = month_idx + 1
        
        # Get actual days in this month
        if month <= today.month:
            # Current year month
            import calendar
            days_in_month = calendar.monthrange(year, month)[1]
            for day in range(1, days_in_month + 1):
                date_obj = datetime(year, month, day).date()
                month_days.append({
                    'date': date_obj,
                    'count': activity_count.get(date_obj, 0)
                })
        else:
            # Previous year month
            import calendar
            prev_year = year - 1
            days_in_month = calendar.monthrange(prev_year, month)[1]
            for day in range(1, days_in_month + 1):
                date_obj = datetime(prev_year, month, day).date()
                month_days.append({
                    'date': date_obj,
                    'count': activity_count.get(date_obj, 0)
                })
        
        monthly_heatmap.append({
            'month_name': month_name,
            'days': month_days
        })
    
    context = {
        'profile': profile,
        'ml_topics': ml_topics,
        'leetcode_problems': leetcode_problems,
        'notes': notes,
        'learning_streak': profile.learning_streak,
        'monthly_heatmap': monthly_heatmap,
        'total_activities': total_activities,
        'current_year': today.year,
        'last_year': today.year - 1,
    }
    
    # Add ML data only if user has access
    if profile.can_access_ml:
        context['total_ml_topics'] = ml_topics.count()
        completed_ml = MLTopicProgress.objects.filter(user=request.user, is_completed=True).count()
        context['completed_ml_topics'] = completed_ml
    
    # Add Development data only if user has access
    if profile.can_access_development:
        context['total_dev_topics'] = dev_topics.count()
        completed_dev = DevelopmentTopicProgress.objects.filter(user=request.user, is_completed=True).count()
        context['completed_dev_topics'] = completed_dev
    
    # Add LeetCode data only if user has access
    if profile.can_access_leetcode:
        context['total_leetcode'] = LeetCodeProblemProgress.objects.filter(user=request.user, solved_date__isnull=False).count()
    

    
    # Add active goals
    from .models import Goal
    active_goals = Goal.objects.filter(user=request.user, is_achieved=False).order_by('deadline')[:3]
    for goal in active_goals:
        goal.update_progress()
    context['active_goals'] = active_goals
    
    # Check if user has incomplete goals and has any learning track access (excluding notes)
    has_learning_track_access = profile.can_access_ml or profile.can_access_leetcode or profile.can_access_development
    
    # Only show notification on fresh login
    fresh_login = request.session.pop('fresh_login', False)
    
    if has_learning_track_access and fresh_login:
        incomplete_goals = Goal.objects.filter(user=request.user, is_achieved=False).count()
        context['show_goal_notification'] = incomplete_goals > 0
    else:
        context['show_goal_notification'] = False
    
    return render(request, 'core/dashboard.html', context)

@login_required
def ml_tracker(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if not profile.can_access_ml:
        return render(request, 'core/access_denied.html', {'section': 'ML Tracker'})
    
    from django.core.paginator import Paginator
    topics = MLTopic.objects.all().prefetch_related('resources')
    for topic in topics:
        # Get user's progress for this topic
        topic_progress, _ = MLTopicProgress.objects.get_or_create(user=request.user, topic=topic)
        topic.is_completed = topic_progress.is_completed
        
        # Count completed resources for this user
        completed_count = 0
        for resource in topic.resources.all():
            resource_progress, _ = MLResourceProgress.objects.get_or_create(user=request.user, resource=resource)
            
            # Check if resource has quiz
            resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
            if resource_quiz:
                # Resource has quiz - count as completed only if quiz is passed
                quiz_passed = MLQuizAttempt.objects.filter(
                    user=request.user, quiz=resource_quiz, passed=True
                ).exists()
                if quiz_passed:
                    completed_count += 1
            else:
                # Resource has no quiz - count as completed if manually marked
                if resource_progress.is_completed:
                    completed_count += 1
        topic.completed_resources = completed_count
    # Final assessment availability
    final_quizzes = MLQuiz.objects.filter(quiz_type='final')
    all_topics = MLTopic.objects.all()
    completed_topics = MLTopicProgress.objects.filter(
        user=request.user, is_completed=True
    ).count()
    can_take_final = completed_topics == all_topics.count()
    
    paginator = Paginator(topics, 12)  # 12 topics per page
    page_number = request.GET.get('page')
    topics = paginator.get_page(page_number)
    
    return render(request, 'core/ml_tracker.html', {
        'topics': topics,
        'final_quizzes': final_quizzes,
        'can_take_final': can_take_final
    })

@login_required
def ml_module_detail(request, topic_id):
    topic = get_object_or_404(MLTopic, id=topic_id)
    
    topic_progress, _ = MLTopicProgress.objects.get_or_create(user=request.user, topic=topic)
    topic.is_completed = topic_progress.is_completed
    
    completed_count = 0
    resources = topic.resources.all()
    for resource in resources:
        resource_progress, _ = MLResourceProgress.objects.get_or_create(user=request.user, resource=resource)
        resource.is_completed = resource_progress.is_completed
        
        # Check if resource quiz is passed
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        if resource_quiz:
            quiz_attempt = MLQuizAttempt.objects.filter(user=request.user, quiz=resource_quiz, passed=True).first()
            resource.quiz_passed = quiz_attempt is not None
            resource.resource_quiz = resource_quiz
            # For resources with quiz, count as completed only if quiz is passed
            if resource.quiz_passed:
                completed_count += 1
        else:
            resource.quiz_passed = False
            resource.resource_quiz = None
            # For resources without quiz, count as completed if manually marked
            if resource_progress.is_completed:
                completed_count += 1
    
    # Get topic quiz and check if all resources are completed
    topic_quiz = topic.quizzes.filter(quiz_type='topic').first()
    
    # Check if ALL resources are completed (either through quiz or manual completion)
    all_resources_completed = True
    for resource in resources:
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        if resource_quiz:
            # Resource has quiz - check if quiz is passed
            quiz_passed = MLQuizAttempt.objects.filter(
                user=request.user, 
                quiz=resource_quiz, 
                passed=True
            ).exists()
            if not quiz_passed:
                all_resources_completed = False
                break
        else:
            # Resource has no quiz - check if manually completed
            resource_progress = MLResourceProgress.objects.filter(
                user=request.user, resource=resource
            ).first()
            if not resource_progress or not resource_progress.is_completed:
                all_resources_completed = False
                break
    
    return render(request, 'core/ml_module_detail.html', {
        'topic': topic,
        'completed_resources': completed_count,
        'resources': resources,
        'topic_quiz': topic_quiz,
        'can_take_topic_quiz': all_resources_completed
    })

@login_required
def toggle_ml_topic(request, topic_id):
    if request.method == 'POST':
        topic = get_object_or_404(MLTopic, id=topic_id)
        progress, created = MLTopicProgress.objects.get_or_create(user=request.user, topic=topic)
        
        # Only allow marking as complete, not unmarking
        if not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            log_activity(request.user, 'ml_topic', topic.id)
            progress.save()
        
        return JsonResponse({'status': 'success', 'completed': progress.is_completed})
    return JsonResponse({'status': 'error'})

@login_required
def ml_resource_detail(request, resource_id):
    resource = get_object_or_404(MLResource, id=resource_id)
    
    # Get YouTube embed URL
    embed_url = None
    if resource.url:
        if 'youtube.com/watch?v=' in resource.url:
            video_id = resource.url.split('v=')[1].split('&')[0]
            embed_url = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtu.be/' in resource.url:
            video_id = resource.url.split('youtu.be/')[1].split('?')[0]
            embed_url = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtube.com/embed/' in resource.url:
            embed_url = resource.url
    
    # Check completion status
    progress, _ = MLResourceProgress.objects.get_or_create(user=request.user, resource=resource)
    
    return render(request, 'core/resource_detail.html', {
        'resource': resource,
        'embed_url': embed_url,
        'is_completed': progress.is_completed,
        'track': 'ml'
    })

@login_required
def development_resource_detail(request, resource_id):
    resource = get_object_or_404(DevelopmentResource, id=resource_id)
    
    # Get YouTube embed URL
    embed_url = None
    if resource.url:
        if 'youtube.com/watch?v=' in resource.url:
            video_id = resource.url.split('v=')[1].split('&')[0]
            embed_url = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtu.be/' in resource.url:
            video_id = resource.url.split('youtu.be/')[1].split('?')[0]
            embed_url = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtube.com/embed/' in resource.url:
            embed_url = resource.url
    
    # Check completion status
    progress, _ = DevelopmentResourceProgress.objects.get_or_create(user=request.user, resource=resource)
    
    return render(request, 'core/resource_detail.html', {
        'resource': resource,
        'embed_url': embed_url,
        'is_completed': progress.is_completed,
        'track': 'development'
    })

@login_required
def toggle_ml_resource(request, resource_id):
    if request.method == 'POST':
        resource = get_object_or_404(MLResource, id=resource_id)
        progress, created = MLResourceProgress.objects.get_or_create(user=request.user, resource=resource)
        
        # Check if resource has a quiz
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        
        if resource_quiz:
            # If resource has quiz, don't allow manual completion
            return JsonResponse({
                'status': 'error', 
                'message': 'This resource requires quiz completion',
                'has_quiz': True,
                'quiz_id': resource_quiz.id
            })
        
        # If no quiz, allow manual completion
        celebrate = False
        if not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            log_activity(request.user, 'ml_resource', resource.id)
            progress.save()
            celebrate = True
        
        return JsonResponse({'status': 'success', 'completed': progress.is_completed, 'celebrate': celebrate})
    return JsonResponse({'status': 'error'})

@login_required
def leetcode_tracker(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if not profile.can_access_leetcode:
        return render(request, 'core/access_denied.html', {'section': 'LeetCode Tracker'})
    
    from django.core.paginator import Paginator
    topics = LeetCodeTopic.objects.all().prefetch_related('problems')
    for topic in topics:
        # Count solved problems for this user in this topic
        solved_count = 0
        for problem in topic.problems.all():
            if LeetCodeProblemProgress.objects.filter(user=request.user, problem=problem, solved_date__isnull=False).exists():
                solved_count += 1
        topic.solved_problems = solved_count
    paginator = Paginator(topics, 12)  # 12 topics per page
    page_number = request.GET.get('page')
    topics = paginator.get_page(page_number)
    return render(request, 'core/leetcode_tracker.html', {'topics': topics})

@login_required
def leetcode_topic_detail(request, topic_id):
    topic = get_object_or_404(LeetCodeTopic, id=topic_id)
    # Count solved problems for this user in this topic and set solved status
    solved_count = 0
    problems = topic.problems.all()
    for problem in problems:
        progress = LeetCodeProblemProgress.objects.filter(user=request.user, problem=problem).first()
        if progress and progress.solved_date:
            problem.solved_date = progress.solved_date
            solved_count += 1
        else:
            problem.solved_date = None
    
    return render(request, 'core/leetcode_topic_detail.html', {
        'topic': topic,
        'solved_problems': solved_count,
        'problems': problems
    })

@csrf_exempt
@login_required
def toggle_leetcode_problem(request, problem_id):
    if request.method == 'POST':
        problem = get_object_or_404(LeetCodeProblem, id=problem_id)
        data = json.loads(request.body)
        action = data.get('action')
        
        progress, created = LeetCodeProblemProgress.objects.get_or_create(
            user=request.user, 
            problem=problem
        )
        
        # Only allow marking as solved, not unmarking
        if action == 'solve' and progress.solved_date is None:
            progress.solved_date = timezone.now()
            log_activity(request.user, 'leetcode', problem.id)
            progress.save()
            
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@login_required
def notes(request):
    from django.core.paginator import Paginator
    user_notes = Note.objects.filter(user=request.user).order_by('-updated_at')
    paginator = Paginator(user_notes, 10)  # 10 notes per page
    page_number = request.GET.get('page')
    notes = paginator.get_page(page_number)
    return render(request, 'core/notes.html', {'notes': notes})

@login_required
def note_detail(request, note_id):
    note = get_object_or_404(Note, id=note_id, user=request.user)
    notes = Note.objects.filter(user=request.user).order_by('-updated_at')
    return render(request, 'core/note_detail.html', {'note': note, 'notes': notes})

def public_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, is_public=True)
    return render(request, 'core/public_note.html', {'note': note})

@login_required
def create_note(request):
    if request.method == 'POST':
        title = request.POST.get('title', 'Untitled')
        content = request.POST.get('content', '')
        category = request.POST.get('category', 'general')
        is_public = bool(request.POST.get('is_public'))
        note = Note.objects.create(
            title=title,
            content=content,
            category=category,
            is_public=is_public,
            user=request.user
        )
        log_activity(request.user, 'note', note.id)
        return redirect('note_detail', note_id=note.id)
    return render(request, 'core/create_note.html')

@login_required
def edit_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, user=request.user)
    if request.method == 'POST':
        note.title = request.POST.get('title', note.title)
        note.content = request.POST.get('content', note.content)
        note.category = request.POST.get('category', note.category)
        note.is_public = bool(request.POST.get('is_public'))
        note.save()
        log_activity(request.user, 'note', note.id)
        return redirect('note_detail', note_id=note.id)
    return render(request, 'core/edit_note.html', {'note': note})

@csrf_exempt
@login_required
def save_note(request, note_id):
    if request.method == 'POST':
        note = get_object_or_404(Note, id=note_id, user=request.user)
        data = json.loads(request.body)
        note.title = data.get('title', note.title)
        note.content = data.get('content', note.content)
        note.save()
        log_activity(request.user, 'note', note.id)
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@login_required
def delete_note(request, note_id):
    if request.method == 'POST':
        note = get_object_or_404(Note, id=note_id, user=request.user)
        note.delete()
        return redirect('notes')
    return redirect('notes')

@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        bio = request.POST.get('bio', '')
        
        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.email = email
        request.user.save()
        
        profile.bio = bio
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        profile.save()
        
        return redirect('profile')
    
    return render(request, 'core/profile.html', {'profile': profile})

@login_required
def development_tracker(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if not profile.can_access_development:
        return render(request, 'core/access_denied.html', {'section': 'Development Tracker'})
    
    from django.core.paginator import Paginator
    topics = DevelopmentTopic.objects.all().prefetch_related('resources')
    for topic in topics:
        # Get user's progress for this topic
        topic_progress, _ = DevelopmentTopicProgress.objects.get_or_create(user=request.user, topic=topic)
        topic.is_completed = topic_progress.is_completed
        
        # Count completed resources for this user
        completed_count = 0
        for resource in topic.resources.all():
            resource_progress, _ = DevelopmentResourceProgress.objects.get_or_create(user=request.user, resource=resource)
            
            # Check if resource has quiz
            resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
            if resource_quiz:
                # Resource has quiz - count as completed only if quiz is passed
                quiz_passed = DevelopmentQuizAttempt.objects.filter(
                    user=request.user, quiz=resource_quiz, passed=True
                ).exists()
                if quiz_passed:
                    completed_count += 1
            else:
                # Resource has no quiz - count as completed if manually marked
                if resource_progress.is_completed:
                    completed_count += 1
        topic.completed_resources = completed_count
    paginator = Paginator(topics, 12)  # 12 topics per page
    page_number = request.GET.get('page')
    topics = paginator.get_page(page_number)
    return render(request, 'core/development_tracker.html', {'topics': topics})

@login_required
def development_topic_detail(request, topic_id):
    topic = get_object_or_404(DevelopmentTopic, id=topic_id)
    
    topic_progress, _ = DevelopmentTopicProgress.objects.get_or_create(user=request.user, topic=topic)
    topic.is_completed = topic_progress.is_completed
    
    completed_count = 0
    resources = topic.resources.all()
    for resource in resources:
        resource_progress, _ = DevelopmentResourceProgress.objects.get_or_create(user=request.user, resource=resource)
        resource.is_completed = resource_progress.is_completed
        
        # Check if resource quiz is passed
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        if resource_quiz:
            quiz_attempt = DevelopmentQuizAttempt.objects.filter(user=request.user, quiz=resource_quiz, passed=True).first()
            resource.quiz_passed = quiz_attempt is not None
            resource.resource_quiz = resource_quiz
            # For resources with quiz, count as completed only if quiz is passed
            if resource.quiz_passed:
                completed_count += 1
        else:
            resource.quiz_passed = False
            resource.resource_quiz = None
            # For resources without quiz, count as completed if manually marked
            if resource_progress.is_completed:
                completed_count += 1
    
    # Get topic quiz and check if all resources are completed
    topic_quiz = topic.quizzes.filter(quiz_type='topic').first()
    
    # Check if ALL resources are completed (either through quiz or manual completion)
    all_resources_completed = True
    for resource in resources:
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        if resource_quiz:
            # Resource has quiz - check if quiz is passed
            quiz_passed = DevelopmentQuizAttempt.objects.filter(
                user=request.user, 
                quiz=resource_quiz, 
                passed=True
            ).exists()
            if not quiz_passed:
                all_resources_completed = False
                break
        else:
            # Resource has no quiz - check if manually completed
            resource_progress = DevelopmentResourceProgress.objects.filter(
                user=request.user, resource=resource
            ).first()
            if not resource_progress or not resource_progress.is_completed:
                all_resources_completed = False
                break
    
    return render(request, 'core/development_topic_detail.html', {
        'topic': topic,
        'completed_resources': completed_count,
        'resources': resources,
        'topic_quiz': topic_quiz,
        'can_take_topic_quiz': all_resources_completed
    })

@login_required
def toggle_development_topic(request, topic_id):
    if request.method == 'POST':
        topic = get_object_or_404(DevelopmentTopic, id=topic_id)
        progress, created = DevelopmentTopicProgress.objects.get_or_create(user=request.user, topic=topic)
        
        # Only allow marking as complete, not unmarking
        if not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            log_activity(request.user, 'dev_topic', topic.id)
            progress.save()
        
        return JsonResponse({'status': 'success', 'completed': progress.is_completed})
    return JsonResponse({'status': 'error'})

@login_required
def toggle_development_resource(request, resource_id):
    if request.method == 'POST':
        resource = get_object_or_404(DevelopmentResource, id=resource_id)
        progress, created = DevelopmentResourceProgress.objects.get_or_create(user=request.user, resource=resource)
        
        # Check if resource has a quiz
        resource_quiz = resource.quizzes.filter(quiz_type='resource').first()
        
        if resource_quiz:
            # If resource has quiz, don't allow manual completion
            return JsonResponse({
                'status': 'error', 
                'message': 'This resource requires quiz completion',
                'has_quiz': True,
                'quiz_id': resource_quiz.id
            })
        
        # If no quiz, allow manual completion
        celebrate = False
        if not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            log_activity(request.user, 'dev_resource', resource.id)
            progress.save()
            celebrate = True
        
        # Auto-complete topic if all resources are completed
        topic = resource.topic
        resources = topic.resources.all()
        
        # Check if ALL resources are completed (either through quiz or manual completion)
        all_resources_completed = True
        for res in resources:
            res_quiz = res.quizzes.filter(quiz_type='resource').first()
            if res_quiz:
                # Resource has quiz - check if quiz is passed
                quiz_passed = DevelopmentQuizAttempt.objects.filter(
                    user=request.user, quiz=res_quiz, passed=True
                ).exists()
                if not quiz_passed:
                    all_resources_completed = False
                    break
            else:
                # Resource has no quiz - check if manually completed
                res_progress = DevelopmentResourceProgress.objects.filter(
                    user=request.user, resource=res
                ).first()
                if not res_progress or not res_progress.is_completed:
                    all_resources_completed = False
                    break
        
        topic_progress, _ = DevelopmentTopicProgress.objects.get_or_create(user=request.user, topic=topic)
        if all_resources_completed and resources.count() > 0:
            if not topic_progress.is_completed:
                topic_progress.is_completed = True
                topic_progress.completed_at = timezone.now()
                topic_progress.save()
                log_activity(request.user, 'dev_topic', topic.id)
        elif topic_progress.is_completed and not all_resources_completed:
            topic_progress.is_completed = False
            topic_progress.completed_at = None
            topic_progress.save()
        
        return JsonResponse({'status': 'success', 'completed': progress.is_completed, 'celebrate': celebrate})
    return JsonResponse({'status': 'error'})















@login_required
def certificates(request):
    ml_certificates = MLCertificate.objects.filter(user=request.user).order_by('-issued_at')
    dev_certificates = DevelopmentCertificate.objects.filter(user=request.user).order_by('-issued_at')
    leetcode_certificates = LeetCodeCertificate.objects.filter(user=request.user).order_by('-issued_at')
    
    all_certificates = []
    for cert in ml_certificates:
        all_certificates.append({'cert': cert, 'track': 'ml', 'track_name': 'Machine Learning'})
    for cert in dev_certificates:
        all_certificates.append({'cert': cert, 'track': 'development', 'track_name': 'Development'})
    for cert in leetcode_certificates:
        all_certificates.append({'cert': cert, 'track': 'leetcode', 'track_name': 'LeetCode'})
    
    # Sort by issued date
    all_certificates.sort(key=lambda x: x['cert'].issued_at, reverse=True)
    
    return render(request, 'core/certificates.html', {'certificates': all_certificates})

@login_required
def ai_assistant(request):
    return render(request, 'core/ai_assistant.html')

@csrf_exempt
@login_required
def ai_chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('models/gemini-2.5-flash')
            
            response = model.generate_content(message)
            
            return JsonResponse({
                'response': response.text,
                'status': 'success'
            })
            
        except Exception as e:
            return JsonResponse({
                'response': f'Gemini API Error: {str(e)}',
                'status': 'error'
            })
    
    return JsonResponse({'error': 'Invalid request method'})

@login_required
def goals(request):
    from .models import Goal
    from django.core.paginator import Paginator
    
    # Check if user has any learning track access (excluding notes)
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    has_learning_track_access = profile.can_access_ml or profile.can_access_leetcode or profile.can_access_development
    
    if not has_learning_track_access:
        return render(request, 'core/access_denied.html', {'section': 'Goals'})
    
    # Update all goals progress
    user_goals = Goal.objects.filter(user=request.user)
    for goal in user_goals:
        goal.update_progress()
    
    # Get updated goals
    goals_list = Goal.objects.filter(user=request.user).order_by('-created_at')
    
    paginator = Paginator(goals_list, 10)
    page_number = request.GET.get('page')
    goals = paginator.get_page(page_number)
    
    return render(request, 'core/goals.html', {'goals': goals})

@login_required
def create_goal(request):
    from .models import Goal
    from datetime import datetime, timedelta
    
    # Check if user has any learning track access (excluding notes)
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    has_learning_track_access = profile.can_access_ml or profile.can_access_leetcode or profile.can_access_development
    
    if not has_learning_track_access:
        return render(request, 'core/access_denied.html', {'section': 'Goals'})
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        category = request.POST.get('category')
        goal_type = request.POST.get('goal_type')
        target_count = int(request.POST.get('target_count'))
        deadline = datetime.strptime(request.POST.get('deadline'), '%Y-%m-%d').date()
        
        goal = Goal.objects.create(
            user=request.user,
            title=title,
            description=description,
            category=category,
            goal_type=goal_type,
            target_count=target_count,
            deadline=deadline
        )
        goal.update_progress()
        
        return redirect('goals')
    
    return render(request, 'core/create_goal.html')

@login_required
def delete_goal(request, goal_id):
    from .models import Goal
    
    if request.method == 'POST':
        goal = get_object_or_404(Goal, id=goal_id, user=request.user)
        goal.delete()
        return redirect('goals')
    
    return redirect('goals')

@csrf_exempt
@login_required
def update_goal_progress(request, goal_id):
    from .models import Goal
    from datetime import timedelta
    
    if request.method == 'POST':
        goal = get_object_or_404(Goal, id=goal_id, user=request.user)
        
        # Debug: Calculate date range
        if goal.goal_type == 'daily':
            start_date = goal.deadline
            end_date = goal.deadline
        elif goal.goal_type == 'weekly':
            start_date = goal.deadline - timedelta(days=6)
            end_date = goal.deadline
        else:  # monthly
            start_date = goal.deadline.replace(day=1)
            end_date = goal.deadline
        
        # Debug: Count manually
        debug_count = 0
        if goal.category == 'ml_topics':
            debug_count = MLTopicProgress.objects.filter(
                user=request.user, 
                is_completed=True, 
                completed_at__isnull=False,
                completed_at__date__gte=start_date,
                completed_at__date__lte=end_date
            ).count()

        
        goal.update_progress()
        
        return JsonResponse({
            'status': 'success',
            'current_count': goal.current_count,
            'progress_percentage': goal.progress_percentage,
            'is_achieved': goal.is_achieved,
            'debug_info': {
                'start_date': str(start_date),
                'end_date': str(end_date),
                'debug_count': debug_count,
                'category': goal.category,
                'goal_type': goal.goal_type
            }
        })
    
    return JsonResponse({'status': 'error'})

# Generic Quiz Views
@login_required
def quiz(request, track, quiz_id):
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    attempt_models = {
        'ml': MLQuizAttempt,
        'development': DevelopmentQuizAttempt,
        'leetcode': LeetCodeQuizAttempt
    }
    
    quiz = get_object_or_404(quiz_models[track], id=quiz_id)
    
    # Check if already passed
    attempt = attempt_models[track].objects.filter(user=request.user, quiz=quiz, passed=True).first()
    if attempt:
        questions_with_answers = []
        for question in quiz.questions.all():
            questions_with_answers.append({
                'question': question,
                'user_answer': question.correct_answer,
                'correct': True
            })
        
        return render(request, 'core/quiz_result.html', {
            'quiz': quiz,
            'attempt': attempt,
            'questions_with_answers': questions_with_answers,
            'passed': True,
            'percentage': (attempt.score / attempt.total_questions) * 100,
            'track': track,
            'show_celebration': False
        })
    
    questions = list(quiz.questions.all())
    return render(request, 'core/quiz.html', {'quiz': quiz, 'questions': questions, 'track': track})

@login_required
def submit_quiz(request, track, quiz_id):
    if request.method == 'POST':
        quiz_models = {
            'ml': MLQuiz,
            'development': DevelopmentQuiz,
            'leetcode': LeetCodeQuiz
        }
        
        attempt_models = {
            'ml': MLQuizAttempt,
            'development': DevelopmentQuizAttempt,
            'leetcode': LeetCodeQuizAttempt
        }
        
        certificate_models = {
            'ml': MLCertificate,
            'development': DevelopmentCertificate,
            'leetcode': LeetCodeCertificate
        }
        
        progress_models = {
            'ml': (MLResourceProgress, MLTopicProgress),
            'development': (DevelopmentResourceProgress, DevelopmentTopicProgress),
            'leetcode': (None, None)
        }
        
        quiz = get_object_or_404(quiz_models[track], id=quiz_id)
        
        score = 0
        total = quiz.questions.count()
        user_answers = {}
        
        for question in quiz.questions.all():
            user_answer = request.POST.get(f'question_{question.id}')
            user_answers[question.id] = user_answer
            if user_answer == question.correct_answer:
                score += 1
        
        percentage = (score / total) * 100
        passed = percentage >= quiz.pass_percentage
        
        # Save attempt
        attempt, created = attempt_models[track].objects.get_or_create(
            user=request.user, quiz=quiz,
            defaults={'score': score, 'total_questions': total, 'passed': passed}
        )
        
        if not created:
            attempt.score = score
            attempt.passed = passed
            attempt.save()
        
        # Generate certificate if passed
        if passed:
            import uuid
            if quiz.quiz_type == 'resource' and track != 'leetcode':
                # Mark resource as completed when quiz is passed
                resource_progress_model = progress_models[track][0]
                if resource_progress_model:
                    resource_progress, _ = resource_progress_model.objects.get_or_create(
                        user=request.user, resource=quiz.resource
                    )
                    if not resource_progress.is_completed:
                        resource_progress.is_completed = True
                        resource_progress.completed_at = timezone.now()
                        resource_progress.save()
                        if track == 'development':
                            log_activity(request.user, 'dev_resource', quiz.resource.id)
                        else:
                            log_activity(request.user, f'{track}_resource', quiz.resource.id)
            
            elif quiz.quiz_type == 'topic':
                certificate, created = certificate_models[track].objects.get_or_create(
                    user=request.user, topic=quiz.topic,
                    defaults={'certificate_id': str(uuid.uuid4())[:8].upper()}
                )
                
                # Mark topic as completed
                topic_progress_model = progress_models[track][1]
                if topic_progress_model:
                    topic_progress, _ = topic_progress_model.objects.get_or_create(
                        user=request.user, topic=quiz.topic
                    )
                    topic_progress.is_completed = True
                    topic_progress.completed_at = timezone.now()
                    topic_progress.save()
                    if track == 'development':
                        log_activity(request.user, 'dev_topic', quiz.topic.id)
                    else:
                        log_activity(request.user, f'{track}_topic', quiz.topic.id)
            
            elif quiz.quiz_type == 'final':
                certificate, created = certificate_models[track].objects.get_or_create(
                    user=request.user, topic=None,
                    defaults={'certificate_id': str(uuid.uuid4())[:8].upper()}
                )
        
        # Show results
        questions_with_answers = []
        for question in quiz.questions.all():
            questions_with_answers.append({
                'question': question,
                'user_answer': user_answers.get(question.id),
                'correct': user_answers.get(question.id) == question.correct_answer
            })
        
        return render(request, 'core/quiz_result.html', {
            'quiz': quiz,
            'attempt': attempt,
            'questions_with_answers': questions_with_answers,
            'passed': passed,
            'percentage': percentage,
            'track': track,
            'show_celebration': True
        })
    
    return redirect('dashboard')

@login_required
def view_certificate_generic(request, track, certificate_id):
    certificate_models = {
        'ml': MLCertificate,
        'development': DevelopmentCertificate,
        'leetcode': LeetCodeCertificate
    }
    
    track_names = {
        'ml': 'Machine Learning',
        'development': 'Development',
        'leetcode': 'LeetCode'
    }
    
    certificate = get_object_or_404(certificate_models[track], certificate_id=certificate_id, user=request.user)
    
    if request.GET.get('pdf'):
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfgen import canvas
        from reportlab.lib.colors import HexColor
        from django.http import HttpResponse
        import io
        
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=landscape(A4))
        width, height = landscape(A4)
        
        # Colors
        primary = HexColor('#4361ee')
        gold = HexColor('#FFD700')
        dark_blue = HexColor('#1e3a8a')
        text_color = HexColor('#1a1a1a')
        gray = HexColor('#666666')
        light_gray = HexColor('#f3f4f6')
        
        # Background and borders
        p.setFillColor(light_gray)
        p.rect(0, 0, width, height, fill=1)
        
        p.setStrokeColor(primary)
        p.setLineWidth(8)
        p.rect(40, 40, width-80, height-80, fill=0)
        
        p.setStrokeColor(gold)
        p.setLineWidth(4)
        p.rect(50, 50, width-100, height-100, fill=0)
        
        # Header
        p.setFillColor(primary)
        p.rect(60, height-120, width-120, 60, fill=1)
        
        p.setFont('Times-Bold', 42)
        p.setFillColor(HexColor('#ffffff'))
        title_text = 'CERTIFICATE OF ACHIEVEMENT'
        text_width = p.stringWidth(title_text, 'Times-Bold', 42)
        p.drawString((width - text_width) / 2, height-105, title_text)
        
        # Content
        p.setFont('Times-Italic', 18)
        p.setFillColor(text_color)
        subtitle = 'This is to certify that'
        text_width = p.stringWidth(subtitle, 'Times-Italic', 18)
        p.drawString((width - text_width) / 2, height-160, subtitle)
        
        # Name
        name = certificate.user.get_full_name() or certificate.user.username
        p.setFont('Times-Bold', 36)
        p.setFillColor(primary)
        text_width = p.stringWidth(name, 'Times-Bold', 36)
        
        p.setFillColor(HexColor('#f8fafc'))
        p.roundRect((width - text_width) / 2 - 20, height-220, text_width + 40, 50, 10, fill=1)
        
        p.setFillColor(primary)
        p.drawString((width - text_width) / 2, height-205, name)
        
        # Course info
        p.setFont('Times-Roman', 16)
        p.setFillColor(gray)
        completion_text = 'has successfully completed the course'
        text_width = p.stringWidth(completion_text, 'Times-Roman', 16)
        p.drawString((width - text_width) / 2, height-250, completion_text)
        
        course_name = f'{track_names[track]} Master Program' if not certificate.topic else f'{track_names[track]}: {certificate.topic.name}'
        p.setFont('Times-Bold', 28)
        p.setFillColor(dark_blue)
        text_width = p.stringWidth(course_name, 'Times-Bold', 28)
        p.drawString((width - text_width) / 2, height-290, course_name)
        
        p.setFont('Times-Italic', 14)
        p.setFillColor(gray)
        proficiency_text = 'and demonstrated exceptional proficiency in the subject matter'
        text_width = p.stringWidth(proficiency_text, 'Times-Italic', 14)
        p.drawString((width - text_width) / 2, height-320, proficiency_text)
        
        p.setFont('Times-Roman', 12)
        p.setFillColor(gray)
        cert_text = 'Certified by Momentum Platform Branch of Semicolons'
        text_width = p.stringWidth(cert_text, 'Times-Roman', 12)
        p.drawString((width - text_width) / 2, height-350, cert_text)
        
        # Footer
        footer_y = 120
        
        # Date
        box_x = 80
        box_width = 150
        p.setFillColor(HexColor('#f8fafc'))
        p.roundRect(box_x, footer_y-10, box_width, 60, 8, fill=1)
        
        p.setFont('Times-Roman', 10)
        p.setFillColor(gray)
        date_label = 'DATE ISSUED'
        label_width = p.stringWidth(date_label, 'Times-Roman', 10)
        p.drawString(box_x + (box_width - label_width) / 2, footer_y + 30, date_label)
        
        p.setFont('Times-Bold', 16)
        p.setFillColor(text_color)
        date_text = certificate.issued_at.strftime('%B %d, %Y')
        date_width = p.stringWidth(date_text, 'Times-Bold', 16)
        p.drawString(box_x + (box_width - date_width) / 2, footer_y + 10, date_text)
        
        # Signature
        sig_x = width/2
        p.setFont('Times-Bold', 22)
        p.setFillColor(primary)
        sig_text = 'Abdullah Al Noman'
        text_width = p.stringWidth(sig_text, 'Times-Bold', 22)
        p.drawString((width - text_width) / 2, footer_y + 20, sig_text)
        
        p.setStrokeColor(text_color)
        p.setLineWidth(2)
        p.line(sig_x - 120, footer_y + 10, sig_x + 120, footer_y + 10)
        
        p.setFont('Times-Roman', 12)
        p.setFillColor(gray)
        title_text = 'Chief Executive Officer'
        text_width = p.stringWidth(title_text, 'Times-Roman', 12)
        p.drawString((width - text_width) / 2, footer_y - 5, title_text)
        
        # Certificate ID
        cert_box_x = width - 230
        cert_box_width = 150
        p.setFillColor(HexColor('#f8fafc'))
        p.roundRect(cert_box_x, footer_y-10, cert_box_width, 60, 8, fill=1)
        
        p.setFont('Times-Roman', 10)
        p.setFillColor(gray)
        cert_label = 'CERTIFICATE ID'
        cert_label_width = p.stringWidth(cert_label, 'Times-Roman', 10)
        p.drawString(cert_box_x + (cert_box_width - cert_label_width) / 2, footer_y + 30, cert_label)
        
        p.setFont('Times-Bold', 16)
        p.setFillColor(text_color)
        cert_id_text = certificate.certificate_id
        cert_id_width = p.stringWidth(cert_id_text, 'Times-Bold', 16)
        p.drawString(cert_box_x + (cert_box_width - cert_id_width) / 2, footer_y + 10, cert_id_text)
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{track}_certificate_{certificate.certificate_id}.pdf"'
        return response
    
    return render(request, 'core/certificate.html', {'certificate': certificate, 'track': track})

# Admin Management Views
def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'core/admin/dashboard.html', {
        'ml_topics': MLTopic.objects.count(),
        'dev_topics': DevelopmentTopic.objects.count(),
        'leetcode_topics': LeetCodeTopic.objects.count(),
        'total_users': User.objects.count()
    })

@user_passes_test(is_admin)
def admin_topics(request):
    ml_topics = MLTopic.objects.all()
    dev_topics = DevelopmentTopic.objects.all()
    leetcode_topics = LeetCodeTopic.objects.all()
    return render(request, 'core/admin/topics.html', {
        'ml_topics': ml_topics,
        'dev_topics': dev_topics,
        'leetcode_topics': leetcode_topics
    })

@user_passes_test(is_admin)
def admin_add_topic(request):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        
        if domain == 'ml':
            MLTopic.objects.create(name=name, description=description)
        elif domain == 'dev':
            DevelopmentTopic.objects.create(name=name, description=description)
        elif domain == 'leetcode':
            LeetCodeTopic.objects.create(name=name, description=description)
        
        return redirect('admin_topics')
    return render(request, 'core/admin/add_topic.html')

@user_passes_test(is_admin)
def admin_resources(request):
    ml_resources = MLResource.objects.select_related('topic').all()
    dev_resources = DevelopmentResource.objects.select_related('topic').all()
    return render(request, 'core/admin/resources.html', {
        'ml_resources': ml_resources,
        'dev_resources': dev_resources
    })

@user_passes_test(is_admin)
def admin_add_resource(request):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        topic_id = request.POST.get('topic_id')
        name = request.POST.get('name')
        url = request.POST.get('url', '')
        
        if not topic_id:
            return redirect('admin_resources')
        
        try:
            if domain == 'ml':
                topic = MLTopic.objects.get(id=topic_id)
                MLResource.objects.create(topic=topic, name=name, url=url)
            elif domain == 'dev':
                topic = DevelopmentTopic.objects.get(id=topic_id)
                DevelopmentResource.objects.create(topic=topic, name=name, url=url)
            return redirect('admin_resources')
        except (MLTopic.DoesNotExist, DevelopmentTopic.DoesNotExist):
            pass
        
        return redirect('admin_resources')
    
    return render(request, 'core/admin/add_resource.html')

@user_passes_test(is_admin)
def admin_problems(request):
    problems = LeetCodeProblem.objects.select_related('topic').all()
    return render(request, 'core/admin/problems.html', {'problems': problems})

@user_passes_test(is_admin)
def admin_add_problem(request):
    if request.method == 'POST':
        topic_id = request.POST.get('topic_id')
        title = request.POST.get('title')
        difficulty = request.POST.get('difficulty')
        leetcode_url = request.POST.get('leetcode_url', '')
        
        topic = LeetCodeTopic.objects.get(id=topic_id) if topic_id else None
        LeetCodeProblem.objects.create(
            topic=topic,
            title=title,
            difficulty=difficulty,
            leetcode_url=leetcode_url
        )
        return redirect('admin_problems')
    
@user_passes_test(is_admin)
def admin_edit_topic(request, topic_id):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        
        if domain == 'ml':
            topic = MLTopic.objects.get(id=topic_id)
        elif domain == 'dev':
            topic = DevelopmentTopic.objects.get(id=topic_id)
        elif domain == 'leetcode':
            topic = LeetCodeTopic.objects.get(id=topic_id)
        
        topic.name = name
        topic.description = description
        topic.save()
        return redirect('admin_topics')
    return redirect('admin_topics')

@user_passes_test(is_admin)
def admin_delete_topic(request, topic_id):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        if domain == 'ml':
            MLTopic.objects.get(id=topic_id).delete()
        elif domain == 'dev':
            DevelopmentTopic.objects.get(id=topic_id).delete()
        elif domain == 'leetcode':
            LeetCodeTopic.objects.get(id=topic_id).delete()
    return redirect('admin_topics')

@user_passes_test(is_admin)
def admin_edit_resource(request, resource_id):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        name = request.POST.get('name')
        url = request.POST.get('url', '')
        
        try:
            if domain == 'ml':
                resource = MLResource.objects.get(id=resource_id)
            elif domain == 'dev':
                resource = DevelopmentResource.objects.get(id=resource_id)
            else:
                return redirect('admin_resources')
            
            resource.name = name
            resource.url = url
            resource.save()
        except (MLResource.DoesNotExist, DevelopmentResource.DoesNotExist):
            pass
        
        return redirect('admin_resources')
    return redirect('admin_resources')

@user_passes_test(is_admin)
def admin_delete_resource(request, resource_id):
    if request.method == 'POST':
        domain = request.POST.get('domain')
        try:
            if domain == 'ml':
                MLResource.objects.get(id=resource_id).delete()
            elif domain == 'dev':
                DevelopmentResource.objects.get(id=resource_id).delete()
        except (MLResource.DoesNotExist, DevelopmentResource.DoesNotExist):
            pass
    return redirect('admin_resources')

@user_passes_test(is_admin)
def admin_edit_problem(request, problem_id):
    if request.method == 'POST':
        title = request.POST.get('title')
        difficulty = request.POST.get('difficulty')
        leetcode_url = request.POST.get('leetcode_url', '')
        
        problem = LeetCodeProblem.objects.get(id=problem_id)
        problem.title = title
        problem.difficulty = difficulty
        problem.leetcode_url = leetcode_url
        problem.save()
        return redirect('admin_problems')
    return redirect('admin_problems')

@user_passes_test(is_admin)
def admin_delete_problem(request, problem_id):
    if request.method == 'POST':
        LeetCodeProblem.objects.get(id=problem_id).delete()
    return redirect('admin_problems')

@user_passes_test(is_admin)
def admin_users(request):
    from django.core.paginator import Paginator
    
    users = User.objects.all().select_related('userprofile').order_by('-date_joined')
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    users = paginator.get_page(page_number)
    
    return render(request, 'core/admin/users.html', {'users': users})

@user_passes_test(is_admin)
def admin_toggle_user_access(request, user_id, track):
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        profile, _ = UserProfile.objects.get_or_create(user=user)
        
        if track == 'ml':
            profile.can_access_ml = not profile.can_access_ml
        elif track == 'development':
            profile.can_access_development = not profile.can_access_development

        elif track == 'leetcode':
            profile.can_access_leetcode = not profile.can_access_leetcode
        elif track == 'approval':
            profile.is_approved = not profile.is_approved
        
        profile.save()
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'error'})

@user_passes_test(is_admin)
def admin_content_management(request):
    tracks = [

        {'name': 'Machine Learning', 'code': 'ml', 'topics': MLTopic.objects.count()},
        {'name': 'Development', 'code': 'development', 'topics': DevelopmentTopic.objects.count()},
        {'name': 'LeetCode', 'code': 'leetcode', 'topics': LeetCodeTopic.objects.count()},
    ]
    
    return render(request, 'core/admin/content_management.html', {'tracks': tracks})

@user_passes_test(is_admin)
def admin_track_topics(request, track):
    from django.core.paginator import Paginator
    
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    track_names = {
        'ml': 'Machine Learning',
        'development': 'Development',
        'leetcode': 'LeetCode'
    }
    
    if track not in topic_models:
        return redirect('admin_content_management')
    
    topics = topic_models[track].objects.all().order_by('id')
    paginator = Paginator(topics, 20)
    page_number = request.GET.get('page')
    topics = paginator.get_page(page_number)
    
    return render(request, 'core/admin/track_topics.html', {
        'topics': topics,
        'track': track,
        'track_name': track_names[track]
    })

@user_passes_test(is_admin)
def admin_create_topic(request, track):
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        order = int(request.POST.get('order', 0))
        
        topic_data = {
            'name': name,
            'description': description
        }
        
        # Only add order if the model has this field
        if hasattr(topic_models[track], '_meta') and any(f.name == 'order' for f in topic_models[track]._meta.fields):
            topic_data['order'] = order
        
        topic_models[track].objects.create(**topic_data)
        
        return redirect('admin_track_topics', track=track)
    
    return render(request, 'core/admin/create_topic.html', {'track': track})

@user_passes_test(is_admin)
def admin_topic_resources(request, track, topic_id):
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    resource_models = {
        'ml': MLResource,
        'development': DevelopmentResource,
        'leetcode': LeetCodeProblem
    }
    
    topic = get_object_or_404(topic_models[track], id=topic_id)
    
    if track == 'leetcode':
        resources = topic.problems.all()
    else:
        resources = topic.resources.all()
    
    return render(request, 'core/admin/topic_resources.html', {
        'topic': topic,
        'resources': resources,
        'track': track
    })

@user_passes_test(is_admin)
def admin_create_resource(request, track, topic_id):
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    resource_models = {
        'ml': MLResource,
        'development': DevelopmentResource,
        'leetcode': LeetCodeProblem
    }
    
    topic = get_object_or_404(topic_models[track], id=topic_id)
    
    if request.method == 'POST':
        if track == 'leetcode':
            title = request.POST.get('title')
            difficulty = request.POST.get('difficulty')
            problem_url = request.POST.get('problem_url', '')
            
            resource_models[track].objects.create(
                title=title,
                difficulty=difficulty,
                problem_url=problem_url,
                topic=topic
            )
        else:
            title = request.POST.get('title')
            resource_type = request.POST.get('resource_type')
            url = request.POST.get('url', '')
            description = request.POST.get('description', '')
            order = int(request.POST.get('order', 0))
            
            resource_data = {
                'title': title,
                'resource_type': resource_type,
                'url': url,
                'description': description,
                'topic': topic
            }
            
            # Only add order if the model has this field
            if hasattr(resource_models[track], '_meta') and any(f.name == 'order' for f in resource_models[track]._meta.fields):
                resource_data['order'] = order
            
            resource_models[track].objects.create(**resource_data)
        
        return redirect('admin_topic_resources', track=track, topic_id=topic_id)
    
    return render(request, 'core/admin/create_resource.html', {
        'topic': topic,
        'track': track
    })

@user_passes_test(is_admin)
def admin_quiz_management(request):
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    quiz_stats = []
    for track, model in quiz_models.items():
        quiz_stats.append({
            'track': track,
            'track_name': track.replace('_', ' ').title(),
            'total_quizzes': model.objects.count(),
            'resource_quizzes': model.objects.filter(quiz_type='resource').count(),
            'topic_quizzes': model.objects.filter(quiz_type='topic').count(),
            'final_quizzes': model.objects.filter(quiz_type='final').count(),
        })
    
    return render(request, 'core/admin/quiz_management.html', {'quiz_stats': quiz_stats})

@user_passes_test(is_admin)
def admin_track_quizzes(request, track):
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    if track not in quiz_models:
        return redirect('admin_quiz_management')
    
    quizzes = quiz_models[track].objects.all().order_by('quiz_type', 'title')
    
    return render(request, 'core/admin/track_quizzes.html', {
        'quizzes': quizzes,
        'track': track,
        'track_name': track.replace('_', ' ').title()
    })

@user_passes_test(is_admin)
def admin_create_quiz(request, track):
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    resource_models = {
        'ml': MLResource,
        'development': DevelopmentResource,
        'leetcode': LeetCodeProblem
    }
    
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    if request.method == 'POST':
        title = request.POST.get('title')
        quiz_type = request.POST.get('quiz_type')
        pass_percentage = int(request.POST.get('pass_percentage', 70))
        topic_id = request.POST.get('topic_id') if request.POST.get('topic_id') else None
        resource_id = request.POST.get('resource_id') if request.POST.get('resource_id') else None
        
        quiz_data = {
            'title': title,
            'quiz_type': quiz_type,
            'pass_percentage': pass_percentage
        }
        
        if topic_id:
            quiz_data['topic'] = topic_models[track].objects.get(id=topic_id)
        
        if resource_id:
            quiz_data['resource'] = resource_models[track].objects.get(id=resource_id)
        
        quiz = quiz_models[track].objects.create(**quiz_data)
        return redirect('admin_quiz_detail', track=track, quiz_id=quiz.id)
    
    topics = topic_models[track].objects.all()
    resources = resource_models[track].objects.all() if track != 'leetcode' else []
    
    return render(request, 'core/admin/create_quiz.html', {
        'track': track,
        'topics': topics,
        'resources': resources
    })

@user_passes_test(is_admin)
def admin_quiz_detail(request, track, quiz_id):
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    quiz = get_object_or_404(quiz_models[track], id=quiz_id)
    questions = quiz.questions.all()
    
    return render(request, 'core/admin/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
        'track': track
    })

@user_passes_test(is_admin)
def admin_create_question(request, track, quiz_id):
    quiz_models = {
        'ml': MLQuiz,
        'development': DevelopmentQuiz,
        'leetcode': LeetCodeQuiz
    }
    
    question_models = {
        'ml': MLQuizQuestion,
        'development': DevelopmentQuizQuestion,
        'leetcode': LeetCodeQuizQuestion
    }
    
    quiz = get_object_or_404(quiz_models[track], id=quiz_id)
    
    if request.method == 'POST':
        question_text = request.POST.get('question_text')
        option_a = request.POST.get('option_a')
        option_b = request.POST.get('option_b')
        option_c = request.POST.get('option_c')
        option_d = request.POST.get('option_d')
        correct_answer = request.POST.get('correct_answer')
        
        question_models[track].objects.create(
            quiz=quiz,
            question_text=question_text,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_answer=correct_answer
        )
        
        return redirect('admin_quiz_detail', track=track, quiz_id=quiz_id)
    
    return render(request, 'core/admin/create_question.html', {
        'quiz': quiz,
        'track': track
    })

@user_passes_test(is_admin)
def admin_delete_quiz(request, track, quiz_id):
    if request.method == 'POST':
        quiz_models = {
            'ml': MLQuiz,
            'development': DevelopmentQuiz,
            'leetcode': LeetCodeQuiz
        }
        
        quiz = get_object_or_404(quiz_models[track], id=quiz_id)
        quiz.delete()
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'error'})

@user_passes_test(is_admin)
def admin_delete_question(request, track, question_id):
    if request.method == 'POST':
        question_models = {
            'ml': MLQuizQuestion,
            'development': DevelopmentQuizQuestion,
            'leetcode': LeetCodeQuizQuestion
        }
        
        question = get_object_or_404(question_models[track], id=question_id)
        question.delete()
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'error'})

@user_passes_test(is_admin)
def admin_delete_resource(request, track, resource_id):
    if request.method == 'POST':
        resource_models = {
            'ml': MLResource,
            'development': DevelopmentResource,
            'leetcode': LeetCodeProblem
        }
        
        resource = get_object_or_404(resource_models[track], id=resource_id)
        resource.delete()
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'error'})

@user_passes_test(is_admin)
def admin_edit_topic(request, track, topic_id):
    topic_models = {
        'ml': MLTopic,
        'development': DevelopmentTopic,
        'leetcode': LeetCodeTopic
    }
    
    topic = get_object_or_404(topic_models[track], id=topic_id)
    
    if request.method == 'POST':
        topic.name = request.POST.get('name')
        topic.description = request.POST.get('description', '')
        
        if hasattr(topic, 'order'):
            topic.order = int(request.POST.get('order', 0))
        
        topic.save()
        return redirect('admin_track_topics', track=track)
    
    return render(request, 'core/admin/edit_topic.html', {
        'topic': topic,
        'track': track
    })

def subscription(request):
    if request.method == 'POST':
        plan = request.POST.get('plan')
        if plan in ['cse_fundamentals', 'leetcode', 'development', 'machine_learning']:
            request.session['selected_plan'] = plan
            return redirect('payment')
    
    return render(request, 'core/subscription.html')

def payment(request):
    return render(request, 'core/payment.html')