from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Use tuple+namespace for each include so template reversing with 'app:route' works
    path('', include(('visitors.urls', 'visitors'), namespace='visitors')),
    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),
    path('security/', include(('security.urls', 'security'), namespace='security')),
    path('dashboard/', include(('dashboard.urls', 'dashboard'), namespace='dashboard')),
    path('api/', include(('api.urls', 'api'), namespace='api')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
