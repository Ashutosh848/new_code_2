from django.db import models
from utils.models import TimestampedModel, StatusModel

class Application(TimestampedModel, StatusModel):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    url = models.URLField(blank=True)
    
    class Meta:
        db_table = 'applications'
        verbose_name = 'Application'
        verbose_name_plural = 'Applications'
    
    def __str__(self):
        return self.name