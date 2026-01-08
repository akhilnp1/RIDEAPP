from django.db import models

class AppConfig(models.Model):
    app_version = models.CharField(max_length=20)
    force_update = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.app_version


class Banner(models.Model):
    title = models.CharField(max_length=100)
    image_url = models.URLField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title
