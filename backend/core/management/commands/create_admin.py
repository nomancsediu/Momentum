from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import UserProfile

class Command(BaseCommand):
    help = 'Create admin user'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write('Admin user already exists')
            return
        
        user = User.objects.create_superuser(
            username='admin',
            email='admin@momentum.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        profile.is_approved = True
        profile.can_access_ml = True
        profile.can_access_leetcode = True
        profile.can_access_development = True
        profile.save()
        
        self.stdout.write('Admin user created!')
        self.stdout.write('Username: admin')
        self.stdout.write('Password: admin123')