from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

from composer import views as composer_views
from home.views import home as home_view
from search import views as search_views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", home_view, name="home"),
    path(
        "admin/asset-composer/upload/",
        composer_views.upload_source_image,
        name="asset_composer_upload",
    ),
    path(
        "admin/asset-composer/image/<int:image_id>/",
        composer_views.image_details,
        name="asset_composer_image",
    ),
    path(
        "admin/asset-composer/<int:page_id>/save/",
        composer_views.save_composition,
        name="asset_composer_save",
    ),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("search/", search_views.search, name="search"),
]


if settings.DEBUG:
    from django.conf.urls.static import static
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns = urlpatterns + [
    path("", include(wagtail_urls)),
]
