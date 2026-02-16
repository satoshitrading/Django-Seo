from django.shortcuts import render


def handler404(request, exception):
    """Return real 404 response and template (no soft-404)."""
    return render(request, "404.html", status=404)
