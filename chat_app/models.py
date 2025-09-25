from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Profile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')
    username=models.CharField(max_length=50,blank=True,null=True)
    first_name=models.CharField(max_length=50,blank=True,null=True)
    last_name=models.CharField(max_length=50,blank=True,null=True)
    profile_picture=models.ImageField(upload_to ='profile_images/', default='default.jpg',blank=True,null=True)
    friends = models.ManyToManyField(User, blank=True,related_name='profile_friends')

    def __str__(self):
        return f"{self.user.username}'s Profile"

#from here
    
class Friendrequest(models.Model):
    sender=models.ForeignKey(User,on_delete=models.CASCADE, related_name="send_request")
    receiver=models.ForeignKey(User,on_delete=models.CASCADE, related_name="receive_request")
    seen=models.BooleanField(default=True)

    def __str__(self):
        return f"{self.sender.username} sent {self.receiver.username} a friend request"





#for notification 

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')  # who gets notified
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"To {self.user.username}: {self.message[:20]}"        




class ChatRoom(models.Model):
    """
    A private chat room between two friends.
    Room names are stored in a consistent format: 'user1_user2' (alphabetical).
    """
    name = models.CharField(max_length=255, unique=True)  # e.g., "alice_bob"
    participants = models.ManyToManyField(User)

    def __str__(self):
        return self.name
    
    @classmethod
    def get_or_create_room(cls, user1, user2):
        usernames = sorted([user1.username, user2.username])
        room_name = f"{usernames[0]}_{usernames[1]}"
        room, created = cls.objects.get_or_create(name=room_name)
        if created:
            room.participants.set([user1, user2])
        return room


class Chat(models.Model):
    """
    A message sent in a ChatRoom.
    """
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} in {self.room.name}: {self.content[:20]}"
    
    
