from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class MLTopic(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class MLTopicProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(MLTopic, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'topic']
    
    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"

class MLResource(models.Model):
    topic = models.ForeignKey(MLTopic, on_delete=models.CASCADE, related_name='resources')
    name = models.CharField(max_length=200)
    url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.topic.name} - {self.name}"

class MLResourceProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resource = models.ForeignKey(MLResource, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'resource']
    
    def __str__(self):
        return f"{self.user.username} - {self.resource.name}"

class LeetCodeTopic(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class LeetCodeProblem(models.Model):
    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]
    
    topic = models.ForeignKey(LeetCodeTopic, on_delete=models.CASCADE, related_name='problems', null=True, blank=True)
    title = models.CharField(max_length=200)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    leetcode_url = models.URLField(blank=True)
    
    def __str__(self):
        return self.title

class LeetCodeProblemProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    problem = models.ForeignKey(LeetCodeProblem, on_delete=models.CASCADE)
    solved_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['user', 'problem']
    
    def __str__(self):
        return f"{self.user.username} - {self.problem.title}"

class Note(models.Model):
    CATEGORY_CHOICES = [
        ('general', 'General'),
        ('ml', 'Machine Learning'),
        ('leetcode', 'LeetCode'),
        ('development', 'Development'),

        ('ideas', 'Ideas'),
        ('tutorial', 'Tutorial'),
    ]
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title

class DevelopmentTopic(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class DevelopmentTopicProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(DevelopmentTopic, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'topic']
    
    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"

class DevelopmentResource(models.Model):
    topic = models.ForeignKey(DevelopmentTopic, on_delete=models.CASCADE, related_name='resources')
    name = models.CharField(max_length=200)
    url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.topic.name} - {self.name}"

class DevelopmentResourceProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resource = models.ForeignKey(DevelopmentResource, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'resource']
    
    def __str__(self):
        return f"{self.user.username} - {self.resource.name}"

class ActivityLog(models.Model):
    ACTIVITY_TYPES = [
        ('ml_topic', 'ML Topic Completed'),
        ('ml_resource', 'ML Resource Completed'),
        ('leetcode', 'LeetCode Problem Solved'),
        ('dev_topic', 'Development Topic Completed'),
        ('dev_resource', 'Development Resource Completed'),

        ('note', 'Note Created/Updated'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    item_id = models.IntegerField(null=True, blank=True)  # ID of the specific item (topic/resource/problem)
    activity_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        pass  # Remove unique constraint for now
    
    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} on {self.activity_date}"

class Goal(models.Model):
    GOAL_TYPES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]
    
    CATEGORY_CHOICES = [
        ('ml_topics', 'ML Topics'),
        ('leetcode', 'LeetCode Problems'),
        ('dev_topics', 'Development Topics'),

        ('notes', 'Notes'),
        ('activities', 'Daily Activities'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    goal_type = models.CharField(max_length=10, choices=GOAL_TYPES)
    target_count = models.IntegerField()
    current_count = models.IntegerField(default=0)
    deadline = models.DateField()
    is_achieved = models.BooleanField(default=False)
    achieved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"
    
    @property
    def progress_percentage(self):
        if self.target_count == 0:
            return 0
        return min(100, (self.current_count / self.target_count) * 100)
    
    def update_progress(self):
        """Update current count based on user's actual progress"""
        from datetime import datetime, timedelta
        
        # Calculate date range based on goal type
        today = timezone.now().date()
        
        if self.goal_type == 'daily':
            # For daily goals, count activities on today only
            start_date = today
            end_date = today
        elif self.goal_type == 'weekly':
            # For weekly goals, count from 7 days ago to today
            start_date = today - timedelta(days=6)
            end_date = today
        else:  # monthly
            # For monthly goals, count from first day of current month to today
            start_date = today.replace(day=1)
            end_date = today
        
        # Count based on category - simplified logic
        if self.category == 'ml_topics':
            # Count all completed ML topics in the date range
            completed_topics = MLTopicProgress.objects.filter(
                user=self.user, 
                is_completed=True, 
                completed_at__isnull=False
            )
            
            count = 0
            for topic in completed_topics:
                completion_date = topic.completed_at.date()
                if start_date <= completion_date <= end_date:
                    count += 1
            self.current_count = count
            
        elif self.category == 'leetcode':
            # Count all solved LeetCode problems in the date range
            solved_problems = LeetCodeProblemProgress.objects.filter(
                user=self.user, 
                solved_date__isnull=False
            )
            
            count = 0
            for problem in solved_problems:
                solve_date = problem.solved_date.date()
                if start_date <= solve_date <= end_date:
                    count += 1
            self.current_count = count
            
        elif self.category == 'dev_topics':
            # Count all completed Development topics in the date range
            completed_topics = DevelopmentTopicProgress.objects.filter(
                user=self.user, 
                is_completed=True,
                completed_at__isnull=False
            )
            
            count = 0
            for topic in completed_topics:
                completion_date = topic.completed_at.date()
                if start_date <= completion_date <= end_date:
                    count += 1
            self.current_count = count
            

            
        elif self.category == 'notes':
            # Count all notes created in the date range
            notes = Note.objects.filter(user=self.user)
            
            count = 0
            for note in notes:
                creation_date = note.created_at.date()
                if start_date <= creation_date <= end_date:
                    count += 1
            self.current_count = count
            
        elif self.category == 'activities':
            # Count unique activity dates in the range
            activities = ActivityLog.objects.filter(user=self.user)
            unique_dates = set()
            
            for activity in activities:
                if start_date <= activity.activity_date <= end_date:
                    unique_dates.add(activity.activity_date)
            
            self.current_count = len(unique_dates)
        
        # Check if goal is achieved
        if self.current_count >= self.target_count and not self.is_achieved:
            self.is_achieved = True
            self.achieved_at = timezone.now()
        elif self.current_count < self.target_count and self.is_achieved:
            self.is_achieved = False
            self.achieved_at = None
        
        self.save()



# ML Quiz Models
class MLQuiz(models.Model):
    QUIZ_TYPES = [
        ('resource', 'Resource Quiz'),
        ('topic', 'Topic Quiz'),
        ('final', 'Final Assessment'),
    ]
    
    topic = models.ForeignKey(MLTopic, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    resource = models.ForeignKey(MLResource, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quiz_type = models.CharField(max_length=10, choices=QUIZ_TYPES, default='resource')
    pass_percentage = models.IntegerField(default=70)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.quiz_type == 'resource':
            return f"ML Resource Quiz: {self.resource.name}"
        elif self.quiz_type == 'final':
            return f"ML Final Assessment: {self.title}"
        return f"ML Topic Quiz: {self.topic.name}"

class MLQuizQuestion(models.Model):
    quiz = models.ForeignKey(MLQuiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    
    def __str__(self):
        return f"{self.quiz.title} - Q{self.id}"

class MLQuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(MLQuiz, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'quiz']
    
    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} ({self.score}/{self.total_questions})"

class MLCertificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(MLTopic, on_delete=models.CASCADE, null=True, blank=True)
    certificate_id = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'topic']
    
    def __str__(self):
        if self.topic:
            return f"ML Certificate: {self.user.username} - {self.topic.name}"
        return f"ML Master Certificate: {self.user.username}"

# Development Quiz Models
class DevelopmentQuiz(models.Model):
    QUIZ_TYPES = [
        ('resource', 'Resource Quiz'),
        ('topic', 'Topic Quiz'),
        ('final', 'Final Assessment'),
    ]
    
    topic = models.ForeignKey(DevelopmentTopic, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    resource = models.ForeignKey(DevelopmentResource, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quiz_type = models.CharField(max_length=10, choices=QUIZ_TYPES, default='resource')
    pass_percentage = models.IntegerField(default=70)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.quiz_type == 'resource':
            return f"Dev Resource Quiz: {self.resource.name}"
        elif self.quiz_type == 'final':
            return f"Dev Final Assessment: {self.title}"
        return f"Dev Topic Quiz: {self.topic.name}"

class DevelopmentQuizQuestion(models.Model):
    quiz = models.ForeignKey(DevelopmentQuiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    
    def __str__(self):
        return f"{self.quiz.title} - Q{self.id}"

class DevelopmentQuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(DevelopmentQuiz, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'quiz']
    
    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} ({self.score}/{self.total_questions})"

class DevelopmentCertificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(DevelopmentTopic, on_delete=models.CASCADE, null=True, blank=True)
    certificate_id = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'topic']
    
    def __str__(self):
        if self.topic:
            return f"Dev Certificate: {self.user.username} - {self.topic.name}"
        return f"Dev Master Certificate: {self.user.username}"

# LeetCode Quiz Models
class LeetCodeQuiz(models.Model):
    QUIZ_TYPES = [
        ('topic', 'Topic Quiz'),
        ('final', 'Final Assessment'),
    ]
    
    topic = models.ForeignKey(LeetCodeTopic, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quiz_type = models.CharField(max_length=10, choices=QUIZ_TYPES, default='topic')
    pass_percentage = models.IntegerField(default=70)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.quiz_type == 'final':
            return f"LeetCode Final Assessment: {self.title}"
        return f"LeetCode Topic Quiz: {self.topic.name}"

class LeetCodeQuizQuestion(models.Model):
    quiz = models.ForeignKey(LeetCodeQuiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    
    def __str__(self):
        return f"{self.quiz.title} - Q{self.id}"

class LeetCodeQuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(LeetCodeQuiz, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'quiz']
    
    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} ({self.score}/{self.total_questions})"

class LeetCodeCertificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(LeetCodeTopic, on_delete=models.CASCADE, null=True, blank=True)
    certificate_id = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'topic']
    
    def __str__(self):
        if self.topic:
            return f"LeetCode Certificate: {self.user.username} - {self.topic.name}"
        return f"LeetCode Master Certificate: {self.user.username}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    learning_streak = models.IntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=False)
    can_access_ml = models.BooleanField(default=False)
    can_access_leetcode = models.BooleanField(default=False)
    can_access_development = models.BooleanField(default=False)

    can_access_notes = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"