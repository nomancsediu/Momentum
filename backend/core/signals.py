from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from allauth.socialaccount.signals import pre_social_login
from .models import UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'can_access_notes': True,
                'is_approved': True,
            }
        )

@receiver(pre_social_login)
def populate_profile(sender, request, sociallogin, **kwargs):
    if sociallogin.account.provider == 'google':
        user = sociallogin.user
        data = sociallogin.account.extra_data
        user.first_name = data.get('given_name', '')
        user.last_name = data.get('family_name', '')
        if not user.username:
            user.username = data.get('email', '').split('@')[0]
