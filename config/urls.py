from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static  # Add this import
from django.conf import settings

from config import error

handler400 = error.handler400
handler403 = error.handler403
handler404 = error.handler404
handler500 = error.handler500
urlpatterns = [
    path('defualt', include('website.urls')),
    path('admin/', admin.site.urls),
    path('school/', include('school.urls')),
    path('account/', include('account.urls')),
    path('records/', include('records.urls')),
    path('', include('authentication.urls')),
    path('financial/', include('financial.urls')),
    path('payments/', include('payments.urls')),  
    path('api/', include('api.urls')),  
    path('schema-viewer/', include('schema_viewer.urls')),
]

# Add static files URL patterns
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls)),
    ]