from django import template
from django.utils.safestring import mark_safe
import markdown

register = template.Library()

@register.filter(name='markdown_to_html')
def markdown_to_html(value):
    """Convert markdown text to HTML"""
    if not value:
        return ''
    
    # Configure markdown with extensions for better formatting
    md = markdown.Markdown(extensions=[
        'markdown.extensions.fenced_code',  # For code blocks
        'markdown.extensions.tables',       # For tables
        'markdown.extensions.nl2br',        # Convert newlines to <br>
        'markdown.extensions.sane_lists',   # Better list handling
        'markdown.extensions.toc',          # Table of contents
        'markdown.extensions.codehilite',   # Syntax highlighting
    ])
    
    # Convert markdown to HTML
    html_content = md.convert(value)
    
    return mark_safe(html_content) 