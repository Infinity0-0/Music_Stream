from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class CustomUser(AbstractUser):
    display_name = models.CharField(max_length=50, unique=True, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=10, null=True, blank=True)
    photo_url = models.URLField(null=True, blank=True)
    firebase_uid = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.display_name or self.username


class Playlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="playlists")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)


class PlaylistSong(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE, related_name="songs")
    youtube_id = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    uploader = models.CharField(max_length=255)
    thumbnail = models.URLField()
