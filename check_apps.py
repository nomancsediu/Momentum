from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

apps = SocialApp.objects.all()
print(f'Total SocialApps: {apps.count()}')
for app in apps:
    print(f'ID: {app.id}, Provider: {app.provider}, Name: {app.name}')
    print(f'  Sites: {[s.domain for s in app.sites.all()]}')

sites = Site.objects.all()
print(f'\nTotal Sites: {sites.count()}')
for site in sites:
    print(f'ID: {site.id}, Domain: {site.domain}')
