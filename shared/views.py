from django.shortcuts import render, redirect
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.models import User
from mime.models import Mime
from django.contrib.auth.forms import UserCreationForm
from django.core.mail import send_mail
from mimeograph_utils import get_flash_messages, set_flash_message
import re

def home(request):
    recent_posts = Mime.objects.all().order_by("-pub_date")[:5]
    return render(request, 'home.html',
            { 'flash': get_flash_messages(request),
                'mimes': recent_posts })


def logout_view(request):
    logout(request)
    set_flash_message(request, 'success', "You were successfully logged out.")
    return redirect('home')

def signup_view(request):
    if request.method == "POST":
        email_re = re.compile(r"\w+@\w+\.\w+")
        username_re = re.compile(r"[\w\d]+")
        if request.POST['password'] != request.POST['password2']:
            set_flash_message(request, 'error', "Password and password confirmation did not match!")
        elif not email_re.match(request.POST['email']):
            set_flash_message(request, 'error', 'Looks like your email address didn\'t match our naive regex.')
        elif not username_re.match(request.POST['username']):
            set_flash_message(request, 'error', "Username must be alphanumeric characters only.")
        elif request.POST['password'] == "" or request.POST['username'] == '' or request.POST['email'] == '' or request.POST['password2'] == '':
            set_flash_message(request, 'error', "Fields must not be blank.")
        else:
            u = User.objects.create_user(request.POST['username'],
            request.POST['email'], request.POST['password'])
            u.save()
            authenticated_user = authenticate(username=u.username,
                    password=request.POST['password'])
            if authenticated_user is None:
                set_flash_message(request,'error',"A strange error occurred. Please try loggin in manually.")
            else:
                login(request, authenticated_user)
                set_flash_message(request, 'success', "Successfully created user.  You have been logged in automatically.")
                return redirect('own_feed')
        return redirect('signup')
    else:
        signup_form = UserCreationForm()
        return render(request,
                'signup.html',
                { 'flash': get_flash_messages(request), 'signup_form': signup_form, 'beans': 'A BUNCH OF BEANS', })

def forgot_password(request):
    if request.method == "POST":
        if User.objects.filter(username=request.POST['username'], email=request.POST['email']).exists():
            u = User.objects.filter(username=request.POST['username'], email=request.POST['email'])[0]
            random_password = "BAKEDBEANS"
            message = "Hey, just wanted to let you know that the password for %s on Mimeograph was reset to %s. Please log in!" % (u.username, random_password)
            u.set_password(random_password)
            u.save()
            send_mail('Password Reset on Mimeograph', message,
                    'noreply@mimeograph.com', [u.email], fail_silently=True)
            set_flash_message(request, 'success', "Password successfully reset for %s." % u.username)
            return redirect('home')
        else:
            set_flash_message(request, 'error', "No user named %s with email address name %s." % (request.POST['username'], request.POST['email']))
            return redirect('forgot_password')
    else:
        return render(request, 'reset.html', {})
