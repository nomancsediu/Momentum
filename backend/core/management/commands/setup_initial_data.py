from django.core.management.base import BaseCommand
from core.models import MLTopic, LeetCodeTopic, DevelopmentTopic

class Command(BaseCommand):
    help = 'Setup initial data for topics'

    def handle(self, *args, **options):
        # Create ML Topics
        ml_topics = [
            'Linear Regression',
            'Logistic Regression', 
            'Decision Trees',
            'Random Forest',
            'Neural Networks'
        ]
        
        for topic_name in ml_topics:
            MLTopic.objects.get_or_create(name=topic_name)
            
        # Create LeetCode Topics
        leetcode_topics = [
            'Arrays',
            'Strings',
            'Linked Lists',
            'Trees',
            'Dynamic Programming'
        ]
        
        for topic_name in leetcode_topics:
            LeetCodeTopic.objects.get_or_create(name=topic_name)
            
        # Create Development Topics
        dev_topics = [
            'Python Basics',
            'Django Framework',
            'JavaScript',
            'React',
            'Database Design'
        ]
        
        for topic_name in dev_topics:
            DevelopmentTopic.objects.get_or_create(name=topic_name)
            
        self.stdout.write(self.style.SUCCESS('Initial data created successfully'))