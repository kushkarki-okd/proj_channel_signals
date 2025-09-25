from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('',views.index,name='index'),
    path('home/',views.home,name='home'),
    path('profile/',views.profile,name='profile'),

    path('dashboard/',views.dashboard, name='dashboard'),
    path('signup/',views.signup, name='signup'),
    path('login_view/',views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),  # change 'logout_view' to 'logout'

    path('suggestion/',views.suggestion,name='suggestion'),
    path('dashboard/<str:action>/<int:user_id>/', views.handle_action, name='handle_action'),
    path('dashboard/requests/', views.received_requests_view, name='received_requests'),


    path('update_profile/',views.update_profile,name='update_profile'),
    path('send_request/',views.send_request,name="send_request"),
    path("friends/",views.friends, name="friends"),
    path("Notification/",views.Notification ,name='Notification'),
    #for consumer
    path("chat/<str:username>/", views.chat_with_friend, name="chat_with_friend"),



] 
urlpatterns+= static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)




#laxmi llaxmi@123
#Krishna kush@123
#Kabita sangita@123