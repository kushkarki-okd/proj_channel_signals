from django.shortcuts import render,redirect
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.shortcuts import redirect, get_object_or_404
import json
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Friendrequest,ChatRoom,Chat
from django.http import HttpResponseForbidden
from django.http import HttpResponseNotAllowed


from .forms import profileForm



from .models import Profile
#from here
from .forms import userform

# Create your views here.

def dashboard(request):
    return render (request,'app/dashboard.html')

def home(request):
    return render(request,"app/home.html")

def index(request):
    return render (request,'app/index.html')
@login_required
def profile(request):
    return render(request,'app/profile.html')    

def signup(request):
    form = userform()
    if request.method == 'POST':
        form = userform(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login_view') 

    context = {'form': form}
    return render(request, 'app/signup.html', context)

def login_view(request):
    error_message=None
    if request.method=='POST':
        username=request.POST['username']
        password=request.POST['password']
        user=authenticate(request,username=username,password=password)
        if user is not None:
            login(request,user)
            return redirect('update_profile')
        else:
            error_message='invalied message'
    contex={'msg':error_message}
    return render(request, 'app/login.html',contex)
@login_required
def logout_view(request):
    logout(request)
    return redirect('login_view')
@login_required
def update_profile(request):
    user=request.user
    profile=Profile.objects.get(user=user)

    form=profileForm(instance=profile)
    if request.method == 'POST':
        form=profileForm(request.POST,request.FILES,instance=profile )
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    contex={'form':form}

    return render(request,'app/update_profile.html',contex)


#from here 
@login_required
def suggestion(request):
    user = request.user

    # Ensure the user has a profile
    profile, created = Profile.objects.get_or_create(user=user)

    # Get all other users
    all_users = get_user_model().objects.all()

    # Get list of current user's friends
    profile_friends = profile.friends.all()

    # Get IDs of users to whom this user has sent a request
    sent_request_ids = Friendrequest.objects.filter(sender=user).values_list('receiver_id', flat=True)

    # Get IDs of users who sent a request to this user
    received_request_ids = Friendrequest.objects.filter(receiver=user).values_list('sender_id', flat=True)

    # Exclude friends, users with pending sent/received requests, and self
    suggested_users = all_users.exclude(
    id__in=profile_friends.values_list('id', flat=True)
).exclude(id=user.id)

    # Get actual received Friendrequest objects to show in the "Your request" section
    received_requests = Friendrequest.objects.filter(receiver=user)

    context = {
        'users': suggested_users,
        'received_requests': received_requests,
        'sent_requests': sent_request_ids  # ✅ Pass to HTML for "Request sent" logic
    }

    return render(request, 'app/suggestion.html', context)
def handle_action(request, action, user_id):
    if request.method == "POST":
        target_user = get_object_or_404(get_user_model(), id=user_id)
        current_user = request.user

        if action == "remove":
            Friendrequest.objects.filter(sender=current_user, receiver=target_user).delete()

        elif action == "accept":
            try:
                # Accept friend request
                friend_request = Friendrequest.objects.get(sender=target_user, receiver=current_user)

                # Make both users friends
                current_profile = Profile.objects.get(user=current_user)
                sender_profile = Profile.objects.get(user=target_user)

                current_profile.friends.add(target_user)
                sender_profile.friends.add(current_user)

                # Delete the friend request after acceptance
                friend_request.delete()

            except Friendrequest.DoesNotExist:
                pass

        elif action == "reject":
            Friendrequest.objects.filter(sender=target_user, receiver=current_user).delete()

        return redirect('suggestion')

    return HttpResponseNotAllowed(['POST'])





from django.http import JsonResponse
def send_request(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            receiver_id = int(data.get('id'))

            if receiver_id == request.user.id:
                return JsonResponse({'error': "You can't send a friend request to yourself."}, status=400)

            receiver = User.objects.get(id=receiver_id)

            # Prevent duplicate friend requests
            existing = Friendrequest.objects.filter(sender=request.user, receiver=receiver).first()
            if existing:
                # Still return current sent requests so frontend stays synced
                sent_ids = Friendrequest.objects.filter(sender=request.user).values_list('receiver_id', flat=True)
                return JsonResponse({
                    'message': 'Friend request already sent',
                    'sent_requests': list(sent_ids)
                }, status=200)

            # Create new friend request
            Friendrequest.objects.create(sender=request.user, receiver=receiver)

            # Fetch updated list of sent request receiver IDs
            sent_ids = Friendrequest.objects.filter(sender=request.user).values_list('receiver_id', flat=True)

            return JsonResponse({
                'message': 'Friend request sent',
                'sent_requests': list(sent_ids)  # ✅ Frontend can use this to update state
            }, status=201)

        except User.DoesNotExist:
            return JsonResponse({'error': 'Receiver not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)
#def send_request(request):
    
    #data=json.loads(request.body)
    #user=get_user_model()
    #receiver=User.objects.get(id=int(data['id']))
    #friend_request=Friendrequest.objects.create(sender=request.user, receiver=receiver)
    #user_id=data["id"]
    #context = {
     #  'users': user,
      #  'sent_requests': list(friend_request)
    #}
    #return JsonResponse({"message": "it is going"},context)  
def received_requests_view(request):
    received_requests = Friendrequest.objects.filter(receiver=request.user)
    return render(request, 'friend_requests.html', {
        'received_requests': received_requests
    })

@login_required
def friends(request):
    user = request.user
    friends = user.profile.friends.all()  # assuming M2M field in Profile model
    friends = friends.exclude(username__isnull=True).exclude(username='')


    return render(request, 'app/friends.html', {'friends': friends})
@login_required
def Notification(request):
    notifications = request.user.notifications.filter(is_read=False)
    contex={
        'notifications':notifications
    }
    return render(request,"app/notification.html",contex)



@login_required
def chat_with_friend(request, username):
    user = request.user
    friend = get_object_or_404(User, username=username)

    # Security check: only allow chatting with friends
    if friend not in user.profile.friends.all():
        return redirect('friends')

    room = ChatRoom.get_or_create_room(user, friend)

    # ✅ Get existing chats
    chats = Chat.objects.filter(room=room).order_by('timestamp')

    return render(request, "app/room.html", {
        'room_name': room.name,
        'friend': friend,
        'chats': chats,  # ✅ This is what was missing
    })