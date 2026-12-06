import logging

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

logger = logging.getLogger(__name__)


@never_cache
@require_GET
def health(request):
    """Sonda di salute: 200 se il database risponde, 503 altrimenti.

    Non espone versioni, percorsi né altri dettagli interni.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        logger.exception("Health check: database non raggiungibile")
        return JsonResponse({"status": "error"}, status=503)
    return JsonResponse({"status": "ok"})
