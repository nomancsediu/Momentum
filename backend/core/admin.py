from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import *

# Enhanced User Admin
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_approval_status', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'userprofile__is_approved')
    
    def get_approval_status(self, obj):
        try:
            return "✅ Approved" if obj.userprofile.is_approved else "❌ Pending"
        except:
            return "❌ No Profile"
    get_approval_status.short_description = 'Status'

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# ML Topic Admin
@admin.register(MLTopic)
class MLTopicAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'get_total_resources', 'get_completion_count']
    search_fields = ['name', 'description']
    ordering = ['name']
    fields = ['name', 'description', 'order']
    
    def get_total_resources(self, obj):
        return obj.resources.count()
    get_total_resources.short_description = 'Resources'
    
    def get_completion_count(self, obj):
        return MLTopicProgress.objects.filter(topic=obj, is_completed=True).count()
    get_completion_count.short_description = 'Completions'

# ML Resource Admin
@admin.register(MLResource)
class MLResourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'topic', 'url', 'get_completion_count']
    list_filter = ['topic']
    search_fields = ['name', 'topic__name']
    fields = ['topic', 'name', 'description', 'url', 'order']
    
    def get_completion_count(self, obj):
        return MLResourceProgress.objects.filter(resource=obj, is_completed=True).count()
    get_completion_count.short_description = 'Completions'

# LeetCode Admin
@admin.register(LeetCodeTopic)
class LeetCodeTopicAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'get_problem_count']
    search_fields = ['name', 'description']
    fields = ['name', 'description']
    
    def get_problem_count(self, obj):
        return obj.problems.count()
    get_problem_count.short_description = 'Problems'

@admin.register(LeetCodeProblem)
class LeetCodeProblemAdmin(admin.ModelAdmin):
    list_display = ['title', 'topic', 'difficulty', 'get_solve_count']
    list_filter = ['difficulty', 'topic']
    search_fields = ['title', 'topic__name']
    fields = ['topic', 'title', 'difficulty', 'leetcode_url']
    
    def get_solve_count(self, obj):
        return LeetCodeProblemProgress.objects.filter(problem=obj, solved_date__isnull=False).count()
    get_solve_count.short_description = 'Solved By'

# Development Admin
@admin.register(DevelopmentTopic)
class DevelopmentTopicAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'get_total_resources', 'get_completion_count']
    search_fields = ['name', 'description']
    fields = ['name', 'description', 'order']
    
    def get_total_resources(self, obj):
        return obj.resources.count()
    get_total_resources.short_description = 'Resources'
    
    def get_completion_count(self, obj):
        return DevelopmentTopicProgress.objects.filter(topic=obj, is_completed=True).count()
    get_completion_count.short_description = 'Completions'

@admin.register(DevelopmentResource)
class DevelopmentResourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'topic', 'url', 'get_completion_count']
    list_filter = ['topic']
    search_fields = ['name', 'topic__name']
    fields = ['topic', 'name', 'description', 'url', 'order']
    
    def get_completion_count(self, obj):
        return DevelopmentResourceProgress.objects.filter(resource=obj, is_completed=True).count()
    get_completion_count.short_description = 'Completions'

# Notes Admin
@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'is_public', 'created_at']
    list_filter = ['is_public', 'created_at', 'user']
    search_fields = ['title', 'content', 'user__username']
    readonly_fields = ['created_at']



@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_approved', 'can_access_ml', 'can_access_leetcode', 'can_access_development', 'can_access_notes', 'learning_streak', 'last_activity']
    list_editable = ['is_approved', 'can_access_ml', 'can_access_leetcode', 'can_access_development', 'can_access_notes']
    list_filter = ['is_approved', 'can_access_ml', 'can_access_leetcode', 'can_access_development', 'can_access_notes']
    search_fields = ['user__username', 'user__email', 'user__first_name', 'user__last_name']
    actions = ['approve_users', 'reset_user_progress', 'grant_all_access', 'revoke_all_access']
    
    def approve_users(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'Successfully approved {updated} users.')
    approve_users.short_description = 'Approve selected users'
    
    def grant_all_access(self, request, queryset):
        updated = queryset.update(
            can_access_ml=True,
            can_access_leetcode=True, 
            can_access_development=True,
            can_access_notes=True
        )
        self.message_user(request, f'Granted all access to {updated} users.')
    grant_all_access.short_description = 'Grant all access to selected users'
    
    def revoke_all_access(self, request, queryset):
        updated = queryset.update(
            can_access_ml=False,
            can_access_leetcode=False, 
            can_access_development=False,
            can_access_notes=False
        )
        self.message_user(request, f'Revoked all access from {updated} users.')
    revoke_all_access.short_description = 'Revoke all access from selected users'
    
    def reset_user_progress(self, request, queryset):
        total_reset = 0
        for profile in queryset:
            user = profile.user
            
            # Count and delete all progress
            counts = {
                'ml_topics': MLTopicProgress.objects.filter(user=user).count(),
                'ml_resources': MLResourceProgress.objects.filter(user=user).count(),
                'dev_topics': DevelopmentTopicProgress.objects.filter(user=user).count(),
                'dev_resources': DevelopmentResourceProgress.objects.filter(user=user).count(),
                'leetcode': LeetCodeProblemProgress.objects.filter(user=user).count(),
                'activities': ActivityLog.objects.filter(user=user).count()
            }
            
            MLTopicProgress.objects.filter(user=user).delete()
            MLResourceProgress.objects.filter(user=user).delete()
            DevelopmentTopicProgress.objects.filter(user=user).delete()
            DevelopmentResourceProgress.objects.filter(user=user).delete()

            LeetCodeProblemProgress.objects.filter(user=user).delete()
            ActivityLog.objects.filter(user=user).delete()
            
            # Reset streak
            profile.learning_streak = 0
            profile.save()
            
            total_reset += sum(counts.values())
        
        self.message_user(request, f'Reset progress for {queryset.count()} users. Removed {total_reset} records.')
    reset_user_progress.short_description = 'Reset all progress for selected users'

# Activity Log Admin
@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_activity_display', 'activity_date', 'created_at']
    list_filter = ['activity_type', 'activity_date', 'user']
    search_fields = ['user__username', 'user__email']
    ordering = ['-activity_date', '-created_at']
    readonly_fields = ['created_at']
    actions = ['delete_selected_activities', 'bulk_delete_by_user', 'bulk_delete_by_type']
    date_hierarchy = 'activity_date'
    
    def get_activity_display(self, obj):
        return f"{obj.get_activity_type_display()} (ID: {obj.item_id})"
    get_activity_display.short_description = 'Activity'
    
    def delete_selected_activities(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'Deleted {count} activities.')
    delete_selected_activities.short_description = 'Delete selected activities'
    
    def bulk_delete_by_user(self, request, queryset):
        users = queryset.values_list('user', flat=True).distinct()
        total_deleted = 0
        for user_id in users:
            count = ActivityLog.objects.filter(user_id=user_id).count()
            ActivityLog.objects.filter(user_id=user_id).delete()
            total_deleted += count
        self.message_user(request, f'Deleted all activities for {len(users)} users. Total: {total_deleted} records.')
    bulk_delete_by_user.short_description = 'Delete ALL activities for selected users'
    
    def bulk_delete_by_type(self, request, queryset):
        activity_types = queryset.values_list('activity_type', flat=True).distinct()
        total_deleted = 0
        for activity_type in activity_types:
            count = ActivityLog.objects.filter(activity_type=activity_type).count()
            ActivityLog.objects.filter(activity_type=activity_type).delete()
            total_deleted += count
        self.message_user(request, f'Deleted all {list(activity_types)} activities. Total: {total_deleted} records.')
    bulk_delete_by_type.short_description = 'Delete ALL activities of selected types'

# Progress Models Admin
@admin.register(MLTopicProgress)
class MLTopicProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'topic', 'is_completed', 'completed_at']
    list_filter = ['is_completed', 'topic', 'completed_at']
    search_fields = ['user__username', 'topic__name']

@admin.register(MLResourceProgress)
class MLResourceProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'is_completed', 'completed_at']
    list_filter = ['is_completed', 'resource__topic', 'completed_at']
    search_fields = ['user__username', 'resource__name']

@admin.register(DevelopmentTopicProgress)
class DevelopmentTopicProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'topic', 'is_completed', 'completed_at']
    list_filter = ['is_completed', 'topic', 'completed_at']
    search_fields = ['user__username', 'topic__name']

@admin.register(DevelopmentResourceProgress)
class DevelopmentResourceProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'is_completed', 'completed_at']
    list_filter = ['is_completed', 'resource__topic', 'completed_at']
    search_fields = ['user__username', 'resource__name']

@admin.register(LeetCodeProblemProgress)
class LeetCodeProblemProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'problem', 'solved_date', 'get_difficulty']
    list_filter = ['problem__difficulty', 'problem__topic', 'solved_date']
    search_fields = ['user__username', 'problem__title']
    
    def get_difficulty(self, obj):
        return obj.problem.difficulty
    get_difficulty.short_description = 'Difficulty'





# Goal Admin
@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'category', 'goal_type', 'current_count', 'target_count', 'progress_percentage', 'is_achieved', 'deadline']
    list_filter = ['category', 'goal_type', 'is_achieved', 'deadline']
    search_fields = ['user__username', 'title']
    readonly_fields = ['current_count', 'is_achieved', 'achieved_at', 'created_at']
    actions = ['update_all_progress', 'reset_goals']
    
    def progress_percentage(self, obj):
        return f"{obj.progress_percentage:.1f}%"
    progress_percentage.short_description = 'Progress'
    
    def update_all_progress(self, request, queryset):
        updated = 0
        for goal in queryset:
            goal.update_progress()
            updated += 1
        self.message_user(request, f'Updated progress for {updated} goals.')
    update_all_progress.short_description = 'Update progress for selected goals'
    
    def reset_goals(self, request, queryset):
        updated = queryset.update(current_count=0, is_achieved=False, achieved_at=None)
        self.message_user(request, f'Reset {updated} goals.')
    reset_goals.short_description = 'Reset selected goals'

# ML Quiz Admin
class MLQuizQuestionInline(admin.TabularInline):
    model = MLQuizQuestion
    extra = 1
    fields = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer']

@admin.register(MLQuiz)
class MLQuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'quiz_type', 'get_linked_item', 'pass_percentage', 'get_question_count', 'get_attempt_count', 'created_at']
    list_filter = ['quiz_type', 'pass_percentage', 'created_at']
    search_fields = ['title', 'topic__name', 'resource__name']
    inlines = [MLQuizQuestionInline]
    actions = ['duplicate_quiz']
    
    def get_linked_item(self, obj):
        if obj.quiz_type == 'resource' and obj.resource:
            return f"Resource: {obj.resource.name}"
        elif obj.quiz_type == 'topic' and obj.topic:
            return f"Topic: {obj.topic.name}"
        elif obj.quiz_type == 'final':
            return "Final Assessment"
        return "Not linked"
    get_linked_item.short_description = 'Linked To'
    
    def get_question_count(self, obj):
        return obj.questions.count()
    get_question_count.short_description = 'Questions'
    
    def get_attempt_count(self, obj):
        return obj.mlquizattempt_set.count()
    get_attempt_count.short_description = 'Attempts'
    
    def duplicate_quiz(self, request, queryset):
        duplicated = 0
        for quiz in queryset:
            new_quiz = MLQuiz.objects.create(
                topic=quiz.topic,
                resource=quiz.resource,
                title=f"{quiz.title} (Copy)",
                description=quiz.description,
                quiz_type=quiz.quiz_type,
                pass_percentage=quiz.pass_percentage
            )
            for question in quiz.questions.all():
                MLQuizQuestion.objects.create(
                    quiz=new_quiz,
                    question_text=question.question_text,
                    option_a=question.option_a,
                    option_b=question.option_b,
                    option_c=question.option_c,
                    option_d=question.option_d,
                    correct_answer=question.correct_answer
                )
            duplicated += 1
        self.message_user(request, f'Successfully duplicated {duplicated} ML quizzes.')
    duplicate_quiz.short_description = 'Duplicate selected quizzes'

@admin.register(MLQuizAttempt)
class MLQuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_quiz_title', 'score', 'total_questions', 'get_percentage', 'passed', 'completed_at']
    list_filter = ['passed', 'quiz__quiz_type', 'completed_at']
    search_fields = ['user__username', 'quiz__title']
    
    def get_quiz_title(self, obj):
        return obj.quiz.title
    get_quiz_title.short_description = 'Quiz'
    
    def get_percentage(self, obj):
        if obj.total_questions > 0:
            return f"{(obj.score / obj.total_questions) * 100:.1f}%"
        return "0%"
    get_percentage.short_description = 'Score %'

@admin.register(MLCertificate)
class MLCertificateAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_certificate_type', 'certificate_id', 'issued_at']
    list_filter = ['topic', 'issued_at']
    search_fields = ['user__username', 'topic__name', 'certificate_id']
    readonly_fields = ['certificate_id', 'issued_at']
    
    def get_certificate_type(self, obj):
        if obj.topic:
            return f"Topic: {obj.topic.name}"
        return "ML Master Certificate"
    get_certificate_type.short_description = 'Certificate Type'

# Development Quiz Admin
class DevelopmentQuizQuestionInline(admin.TabularInline):
    model = DevelopmentQuizQuestion
    extra = 1
    fields = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer']

@admin.register(DevelopmentQuiz)
class DevelopmentQuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'quiz_type', 'get_linked_item', 'pass_percentage', 'get_question_count', 'get_attempt_count', 'created_at']
    list_filter = ['quiz_type', 'pass_percentage', 'created_at']
    search_fields = ['title', 'topic__name', 'resource__name']
    inlines = [DevelopmentQuizQuestionInline]
    actions = ['duplicate_quiz']
    
    def get_linked_item(self, obj):
        if obj.quiz_type == 'resource' and obj.resource:
            return f"Resource: {obj.resource.name}"
        elif obj.quiz_type == 'topic' and obj.topic:
            return f"Topic: {obj.topic.name}"
        elif obj.quiz_type == 'final':
            return "Final Assessment"
        return "Not linked"
    get_linked_item.short_description = 'Linked To'
    
    def get_question_count(self, obj):
        return obj.questions.count()
    get_question_count.short_description = 'Questions'
    
    def get_attempt_count(self, obj):
        return obj.developmentquizattempt_set.count()
    get_attempt_count.short_description = 'Attempts'
    
    def duplicate_quiz(self, request, queryset):
        duplicated = 0
        for quiz in queryset:
            new_quiz = DevelopmentQuiz.objects.create(
                topic=quiz.topic,
                resource=quiz.resource,
                title=f"{quiz.title} (Copy)",
                description=quiz.description,
                quiz_type=quiz.quiz_type,
                pass_percentage=quiz.pass_percentage
            )
            for question in quiz.questions.all():
                DevelopmentQuizQuestion.objects.create(
                    quiz=new_quiz,
                    question_text=question.question_text,
                    option_a=question.option_a,
                    option_b=question.option_b,
                    option_c=question.option_c,
                    option_d=question.option_d,
                    correct_answer=question.correct_answer
                )
            duplicated += 1
        self.message_user(request, f'Successfully duplicated {duplicated} Development quizzes.')
    duplicate_quiz.short_description = 'Duplicate selected quizzes'

@admin.register(DevelopmentQuizAttempt)
class DevelopmentQuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_quiz_title', 'score', 'total_questions', 'get_percentage', 'passed', 'completed_at']
    list_filter = ['passed', 'quiz__quiz_type', 'completed_at']
    search_fields = ['user__username', 'quiz__title']
    
    def get_quiz_title(self, obj):
        return obj.quiz.title
    get_quiz_title.short_description = 'Quiz'
    
    def get_percentage(self, obj):
        if obj.total_questions > 0:
            return f"{(obj.score / obj.total_questions) * 100:.1f}%"
        return "0%"
    get_percentage.short_description = 'Score %'

@admin.register(DevelopmentCertificate)
class DevelopmentCertificateAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_certificate_type', 'certificate_id', 'issued_at']
    list_filter = ['topic', 'issued_at']
    search_fields = ['user__username', 'topic__name', 'certificate_id']
    readonly_fields = ['certificate_id', 'issued_at']
    
    def get_certificate_type(self, obj):
        if obj.topic:
            return f"Topic: {obj.topic.name}"
        return "Development Master Certificate"
    get_certificate_type.short_description = 'Certificate Type'

# LeetCode Quiz Admin
class LeetCodeQuizQuestionInline(admin.TabularInline):
    model = LeetCodeQuizQuestion
    extra = 1
    fields = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer']

@admin.register(LeetCodeQuiz)
class LeetCodeQuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'quiz_type', 'get_linked_item', 'pass_percentage', 'get_question_count', 'get_attempt_count', 'created_at']
    list_filter = ['quiz_type', 'pass_percentage', 'created_at']
    search_fields = ['title', 'topic__name']
    inlines = [LeetCodeQuizQuestionInline]
    actions = ['duplicate_quiz']
    
    def get_linked_item(self, obj):
        if obj.quiz_type == 'topic' and obj.topic:
            return f"Topic: {obj.topic.name}"
        elif obj.quiz_type == 'final':
            return "Final Assessment"
        return "Not linked"
    get_linked_item.short_description = 'Linked To'
    
    def get_question_count(self, obj):
        return obj.questions.count()
    get_question_count.short_description = 'Questions'
    
    def get_attempt_count(self, obj):
        return obj.leetcodequizattempt_set.count()
    get_attempt_count.short_description = 'Attempts'
    
    def duplicate_quiz(self, request, queryset):
        duplicated = 0
        for quiz in queryset:
            new_quiz = LeetCodeQuiz.objects.create(
                topic=quiz.topic,
                title=f"{quiz.title} (Copy)",
                description=quiz.description,
                quiz_type=quiz.quiz_type,
                pass_percentage=quiz.pass_percentage
            )
            for question in quiz.questions.all():
                LeetCodeQuizQuestion.objects.create(
                    quiz=new_quiz,
                    question_text=question.question_text,
                    option_a=question.option_a,
                    option_b=question.option_b,
                    option_c=question.option_c,
                    option_d=question.option_d,
                    correct_answer=question.correct_answer
                )
            duplicated += 1
        self.message_user(request, f'Successfully duplicated {duplicated} LeetCode quizzes.')
    duplicate_quiz.short_description = 'Duplicate selected quizzes'

@admin.register(LeetCodeQuizAttempt)
class LeetCodeQuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_quiz_title', 'score', 'total_questions', 'get_percentage', 'passed', 'completed_at']
    list_filter = ['passed', 'quiz__quiz_type', 'completed_at']
    search_fields = ['user__username', 'quiz__title']
    
    def get_quiz_title(self, obj):
        return obj.quiz.title
    get_quiz_title.short_description = 'Quiz'
    
    def get_percentage(self, obj):
        if obj.total_questions > 0:
            return f"{(obj.score / obj.total_questions) * 100:.1f}%"
        return "0%"
    get_percentage.short_description = 'Score %'

@admin.register(LeetCodeCertificate)
class LeetCodeCertificateAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_certificate_type', 'certificate_id', 'issued_at']
    list_filter = ['topic', 'issued_at']
    search_fields = ['user__username', 'topic__name', 'certificate_id']
    readonly_fields = ['certificate_id', 'issued_at']
    
    def get_certificate_type(self, obj):
        if obj.topic:
            return f"Topic: {obj.topic.name}"
        return "LeetCode Master Certificate"
    get_certificate_type.short_description = 'Certificate Type'

# Admin Site Customization
admin.site.site_header = "SkillFlow Admin Panel"
admin.site.site_title = "SkillFlow Admin"
admin.site.index_title = "Welcome to SkillFlow Administration"