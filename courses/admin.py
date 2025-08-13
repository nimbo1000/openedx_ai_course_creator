from django.contrib import admin
from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'organization', 'course_run', 'language', 'self_paced', 'created_at']
    list_filter = ['organization', 'language', 'self_paced', 'certificate_enabled', 'discussion_enabled', 'created_at', 'updated_at']
    search_fields = ['title', 'description', 'filename', 'organization', 'target_audience']
    readonly_fields = ['filename', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'filename')
        }),
        ('Organization & Course Settings', {
            'fields': ('organization', 'course_run', 'language', 'course_image')
        }),
        ('Course Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Course Structure', {
            'fields': ('duration_weeks', 'weekly_effort', 'self_paced')
        }),
        ('Grading Policy', {
            'fields': ('pass_grade', 'fail_grade')
        }),
        ('Course Features', {
            'fields': ('certificate_enabled', 'discussion_enabled')
        }),
        ('Advanced Settings', {
            'fields': ('advanced_modules', 'course_benefits', 'target_audience'),
            'classes': ('collapse',)
        }),
        ('Curriculum Data', {
            'fields': ('curriculum_data',),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    ) 