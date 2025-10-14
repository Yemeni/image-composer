from django.http import Http404

from wagtail.models import Site


def home(request):
    site = Site.find_for_request(request)
    if site is None:
        raise Http404("No site configured")
    return site.root_page.specific.serve(request)
