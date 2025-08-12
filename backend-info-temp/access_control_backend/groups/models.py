from django.db import models
from utils.models import TimestampedModel

class Group(TimestampedModel):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    
    # Many-to-many relationship with applications
    applications = models.ManyToManyField(
        'applications.Application', 
        blank=True, 
        related_name='groups'
    )
    
    class Meta:
        db_table = 'groups'
        verbose_name = 'Group'
        verbose_name_plural = 'Groups'
    
    def __str__(self):
        return self.name