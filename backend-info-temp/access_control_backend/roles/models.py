from django.db import models
from django.contrib.auth.models import Permission
from utils.models import TimestampedModel

class Role(TimestampedModel):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    
    # Many-to-many relationships
    groups = models.ManyToManyField('groups.Group', blank=True, related_name='roles')
    permissions = models.ManyToManyField(Permission, blank=True, related_name='roles')
    
    class Meta:
        db_table = 'roles'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
    
    def __str__(self):
        return self.name