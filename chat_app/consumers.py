import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import User,Chat,ChatRoom
from channels.db import database_sync_to_async

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        print("User in scope:", user)
        print("Is authenticated:", user.is_authenticated)
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

    # Extract the friend username from room name
        '''try:
            user1, user2 = [u.strip() for u in self.room_name.split("_")]
           # user1, user2 = self.room_name.split("_")
            print(f"user.username={user.username!r}, user1={user1!r}, user2={user2!r}")

            print(f"Username {user.username} is not in [{user1}, {user2}] — closing socket")
            #if str(user.username) not in [user1, user2]:
            if user.username.lower() not in [user1.lower(), user2.lower()]:

                print(f"{user.username} is NOT in room — closing socket")
                await self.close()
                return

            friend_username = user1 if user.username == user2 else user2
            friend_user = await database_sync_to_async(User.objects.get)(username=friend_username)

            if not await database_sync_to_async(user.profile.friends.filter(id=friend_user.id).exists)():
                await self.close()
                return
        except:
            await self.close()
            return '''
        try:
        # Extract usernames from the room name
            user1, user2 = [u.strip() for u in self.room_name.split("_")]

            # Normalize usernames to lowercase
            usernames_sorted = sorted([user1.lower(), user2.lower()])
            logged_in_username = user.username.strip().lower()

            print(f"user.username={user.username!r}, user1={user1!r}, user2={user2!r}")
            print(f"Checking if logged-in user '{logged_in_username}' in {usernames_sorted}")

            # Check if logged-in user is one of the participants
            if logged_in_username not in usernames_sorted:
                print(f"{user.username} is NOT in room — closing socket")
                await self.close()
                return

            # Identify friend's username (the other participant)
            friend_username = usernames_sorted[1] if logged_in_username == usernames_sorted[0] else usernames_sorted[0]

            # Fetch friend user case-insensitively
            friend_user = await database_sync_to_async(User.objects.get)(username__iexact=friend_username)

            # Check if friend_user is in user's friends
            is_friend = await database_sync_to_async(
                lambda: user.profile.friends.filter(id=friend_user.id).exists()
            )()

            if not is_friend:
                print(f"{friend_username} is not a friend of {user.username} — closing socket")
                await self.close()
                return

        except Exception as e:
            print("Exception in connect:", e)
            await self.close()
            return


        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        group = await self.get_room(self.room_group_name)   #study 
        chat_obj = Chat(
            content=message,
            room=group,               # Correct field name here
            sender=self.scope["user"] # Correct field name here
        )

        await database_sync_to_async(chat_obj.save)()

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': self.scope["user"].username,
            }
        )

    async def chat_message(self, event):
        message = event['message']
        username= event['username']

        await self.send(text_data=json.dumps({
            'message': message,
            'username': username
        }))


   #''' @database_sync_to_async
    #def get_group(self, group_name):
      #  return Group.objects.get(name=group_name)'''
    @database_sync_to_async
    def get_room(self, room_name):
        room, created = ChatRoom.objects.get_or_create(name=room_name)
        return room
