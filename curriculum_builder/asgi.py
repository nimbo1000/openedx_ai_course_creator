"""
ASGI config for curriculum_builder project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'curriculum_builder.settings')

application = get_asgi_application() 