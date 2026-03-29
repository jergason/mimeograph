from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django import forms
from datetime import datetime

class MimeographProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    following = models.ManyToManyField('self', symmetrical=False, through='Following')

    def __str__(self):
        return "%s" % self.user.username

    def create_mimeograph_profile(sender, instance, created, **kwargs):
        if created:
            prof, res = MimeographProfile.objects.get_or_create(user=instance)
            Following.objects.get_or_create(follower=prof, followee=prof)

    post_save.connect(create_mimeograph_profile, sender=User)

    def get_all_followees(self, include_self=False):
        followees = [f.followee for f in Following.objects.filter(follower=self)]
        if include_self:
            return followees
        else:
            return [x for x in followees if x.user.username != self.user.username]

    def get_all_followees_without_self(self):
        return self.get_all_followees(False)

    def get_all_followers(self, include_self=False):
        followers = [f.follower for f in Following.objects.filter(followee=self)]
        if include_self:
            return followers
        else:
            return [x for x in followers if x.user.username != self.user.username]

    def get_all_followers_without_self(self):
        return self.get_all_followers(False)

    def number_of_followers(self, include_self=False):
        return len(self.get_all_followers(include_self))

    def number_of_followees(self, include_self=False):
        return len(self.get_all_followees(include_self))

    def most_recent_post_content(self):
        if self.mime_set.all().exists():
            return self.mime_set.all().order_by('-pub_date')[0].content
        else:
            return None


class Following(models.Model):
    follower = models.ForeignKey(MimeographProfile, related_name='follower', on_delete=models.CASCADE)
    followee = models.ForeignKey(MimeographProfile, related_name='followee', on_delete=models.CASCADE)

    def __str__(self):
        return "%s is following %s" % (self.follower.user.username,
                self.followee.user.username)


class List(models.Model):
    name = models.CharField(max_length=201)

class Mime(models.Model):
    author = models.ForeignKey(MimeographProfile, on_delete=models.CASCADE)
    content = models.TextField()
    pub_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "by %s on %s" % (self.author.user.username, self.pub_date)

class MimeForm(forms.Form):
    content = forms.FileField(label="Upload an image.")
