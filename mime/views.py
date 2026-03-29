from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from mime.models import Following, Mime, MimeForm, MimeographProfile
from datetime import datetime
from mimeograph_utils import *
from os import remove

@login_required
def own_feed(request):
    followees = request.user.mimeographprofile.get_all_followees(True)
    posts = Mime.objects.filter(author__in=followees).order_by('-pub_date')
    form = MimeForm()

    return render(request, 'own_feed.html',
            {
                'u': request.user,
                'mimes': posts,
                'followees': followees,
                'form': form,
                'flash': get_flash_messages(request)
            })


def other_feed(request, user_name):
    user = User.objects.filter(username=user_name)
    if request.user.username == user_name:
        return redirect('own_feed')
    if user.count() == 0:
        set_flash_message(request, 'error', "Feed for %s not found." % user_name)
        return redirect('own_feed')
    else:
        user = user[0]
        posts = Mime.objects.filter(author=user.mimeographprofile)
        is_current_user_following = Following.objects.filter(
            follower=request.user.mimeographprofile,
            followee=User.objects.get(username=user_name).mimeographprofile
        ).exists() if request.user.is_authenticated else False
        return render(request, 'other_feed.html',
                { 'u': user, 'mimes': posts,
                    'other_user': user_name,
                    'other_user_id': User.objects.get(username=user_name).id,
                    'is_current_user_following': is_current_user_following,
                    'flash': get_flash_messages(request) })

@login_required
def follow(request, user_name):
    if request.method == "POST":
        followee_id = request.POST['id']
        following, already_follow = Following.objects.get_or_create(
            followee=MimeographProfile.objects.get(pk=followee_id),
            follower=request.user.mimeographprofile)
        following.save()
        set_flash_message(request, 'success', "You successfully followed %s." % MimeographProfile.objects.get(pk=followee_id).user.username)
    else:
        error_for_get_to_post_url(request)
    return redirect("own_feed")


@login_required
def unfollow(request, user_name):
    if request.method == "POST":
        Following.objects.filter(follower=request.user.mimeographprofile,
                followee=MimeographProfile.objects.get(pk=request.POST['id'])).delete()
        set_flash_message(request, 'succes', "Sucessfully unfollowed %s." %
                user_name)
    else:
        error_for_get_to_post_url(request)
    return redirect('own_feed')



@login_required
def mime_create(request):
    if request.method == "POST":
        form = MimeForm(request.POST, request.FILES)
        if form.is_valid():
            img = handle_uploaded_image(request.FILES['content'])
            if img is None:
                set_flash_message(request, 'error', "Image could not be found or was not a valid image. Please try again.")
                return redirect('own_feed')
            mime = Mime(author=request.user.mimeographprofile, content=img)
            mime.save()
            set_flash_message(request, 'success', "Mime successfully posted.")
        else:
            set_flash_message(request, 'error', "Invalid input data. Try again with more valid data.")
    else:
        error_for_get_to_post_url(request)
    return redirect('own_feed')

@login_required
def mime_delete(request):
    if request.method == "POST":
        mime = Mime.objects.get(pk=request.POST['id'])
        if mime.author != request.user.mimeographprofile:
            set_flash_message(request, 'error', "You sneaky dog! You can't delete a Mime that isn't yours!")
        else:
            mime.delete()
            set_flash_message(request, 'success', "Successfully deleted mime.")
    else:
        error_for_get_to_post_url(request)
    return redirect('own_feed')


def get_follows(request, user_name, followers_or_followees):
    if not User.objects.filter(username=user_name).exists():
        set_flash_message(request, 'warning', "No user named %s exists." % user_name)
        return redirect('own_feed')

    u = User.objects.get(username=user_name)
    user_is_following = Following.objects.filter(
        follower=request.user.mimeographprofile,
        followee=u.mimeographprofile
    ).exists() if (request.user.is_authenticated) else False
    user_id = u.mimeographprofile.id

    follows = []
    follow_word = ''
    if followers_or_followees == "followers":
        follows = u.mimeographprofile.get_all_followers(False)
        follow_word = 'following'
    elif followers_or_followees == "followees":
        follows = u.mimeographprofile.get_all_followees(False)
        follow_word = 'being followed by'
    else:
        raise ValueError("currently only supports 'followers' or 'followees' as arguments.")

    return render(request, 'follow.html',
            {
                'follow_word': follow_word,
                'user_name': user_name,
                'logged_in_user_is_following': user_is_following,
                'user_profile_id': user_id,
                'follows': follows
            })

def get_followers(request, user_name):
    return get_follows(request, user_name, 'followers')

def get_following(request, user_name):
    return get_follows(request, user_name, 'followees')

def handle_uploaded_image(f):
    destination = open("tmp/%s" % f.name, 'wb+')
    for chunk in f.chunks():
        destination.write(chunk)
    destination.close()
    image_as_ASCII = convert_image("tmp/%s" % f.name)
    remove("tmp/%s" % f.name)
    return image_as_ASCII
