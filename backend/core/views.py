from django.http import JsonResponse


def api_root(request):
    """Root metadata endpoint describing the Transport Requests REST API."""
    return JsonResponse({
        'service': 'transport-requests-system',
        'architecture': 'Clean Architecture + Django REST Framework',
        'status': 'ok',
        'endpoints': {
            'health': '/health/',
            'auth_login': '/api/transport/auth/login/',
            'transport_requests': '/api/transport/requests/',
            'crane_requests': '/api/transport/crane-requests/',
            'joint_requests': '/api/transport/joint_requests/',
            'users': '/api/transport/users/',
            'admin': '/admin/',
        },
    })


def health_check(request):
    """Lightweight liveness probe endpoint."""
    return JsonResponse({'status': 'ok'})
