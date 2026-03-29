from django.urls import path
from mime import views

urlpatterns = [
    path('', views.own_feed, name='own_feed'),
    path('create_mime/', views.mime_create, name='mime_create'),
    path('delete_mime/', views.mime_delete, name='mime_delete'),
    path('<str:user_name>/', views.other_feed, name='other_feed'),
    path('<str:user_name>/follow/', views.follow, name='follow'),
    path('<str:user_name>/unfollow/', views.unfollow, name='unfollow'),
    path('<str:user_name>/followers/', views.get_followers, name='get_followers'),
    path('<str:user_name>/following/', views.get_following, name='get_following'),
]
