from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import *

class Command(BaseCommand):
    help = 'Clear all user data and progress from the project'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirm the deletion of all data',
        )

    def handle(self, *args, **options):
        if not options['confirm']:
            self.stdout.write(
                self.style.WARNING(
                    'This will delete ALL user data and progress. '
                    'Use --confirm to proceed.'
                )
            )
            return

        # Clear all progress data
        MLTopicProgress.objects.all().delete()
        MLResourceProgress.objects.all().delete()
        DevelopmentTopicProgress.objects.all().delete()
        DevelopmentResourceProgress.objects.all().delete()
        LeetCodeProblemProgress.objects.all().delete()
        ActivityLog.objects.all().delete()
        Note.objects.all().delete()

        # Reset user profiles (skip last_activity as it's auto_now)
        UserProfile.objects.all().update(learning_streak=0)

        # Delete all non-superuser accounts
        User.objects.filter(is_superuser=False).delete()

        self.stdout.write(
            self.style.SUCCESS('Successfully cleared all project data!')
        )