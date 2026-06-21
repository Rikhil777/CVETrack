from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import UserProfile


# This function runs automatically every time a User object is saved
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    # 'created' is True only when a brand new user is made
    if created:
        UserProfile.objects.create(user=instance)