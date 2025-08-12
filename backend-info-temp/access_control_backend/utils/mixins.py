from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

class BulkActionMixin:
    """Mixin to add bulk actions to ViewSets."""
    
    @action(detail=False, methods=['post'])
    def bulk_delete(self, request):
        """Bulk delete objects by IDs."""
        ids = request.data.get('ids', [])
        if not ids:
            return Response({'error': 'No IDs provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        deleted_count = self.get_queryset().filter(id__in=ids).delete()[0]
        return Response({'deleted_count': deleted_count}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['patch'])
    def bulk_update(self, request):
        """Bulk update objects by IDs."""
        ids = request.data.get('ids', [])
        update_data = request.data.get('data', {})
        
        if not ids or not update_data:
            return Response({'error': 'IDs and update data required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        updated_count = self.get_queryset().filter(id__in=ids).update(**update_data)
        return Response({'updated_count': updated_count}, status=status.HTTP_200_OK)

class StatusToggleMixin:
    """Mixin to add status toggle functionality."""
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """Toggle object status between active and inactive."""
        obj = self.get_object()
        obj.status = 'inactive' if obj.status == 'active' else 'active'
        obj.save()
        return Response({'status': obj.status}, status=status.HTTP_200_OK)
