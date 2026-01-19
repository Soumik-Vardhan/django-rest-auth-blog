from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class UserSecurity(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True,blank=True)

    def is_locked(self):
        if self.locked_until and self.locked_until>timezone.now():
            return True
        return False
    def lock(self,minutes=15):
        self.locked_until = timezone.now()+timedelta(minutes=minutes)
        self.save()
    def reset(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save()
    