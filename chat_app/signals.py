from django.db.models.signals import post_save
from django.conf import settings
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile
from .models import Friendrequest, Notification

@receiver(post_save,sender=User)
def create_profile(sender,instance,created,**kwargs):
    if created:
        Profile.objects.create(user=instance, username=instance.username,last_name=instance.last_name, first_name=instance.first_name)



#for notification
@receiver(post_save, sender=Friendrequest)
def create_friend_request_notification(sender, instance, created, **kwargs):
    if created:
        sender_user = instance.sender
        receiver_user = instance.receiver

        Notification.objects.create(
            user=receiver_user,
            message=f"{sender_user.username} has sent you a friend request."
        )        