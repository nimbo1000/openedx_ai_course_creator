"""
WSGI config for curriculum_builder project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'curriculum_builder.settings')

application = get_wsgi_application() 