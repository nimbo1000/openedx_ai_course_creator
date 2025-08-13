from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import datetime, timezone as dt_timezone


class Course(models.Model):
    # Basic course information
    title = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    filename = models.CharField(max_length=255, unique=True)
    
    # Organization and course settings
    organization = models.CharField(max_length=100, default="CurriculumBuilder", help_text="Organization name for the course")
    course_run = models.CharField(max_length=20, default="2025", help_text="Course run/year (e.g., 2025, Fall2025)")
    
    # Course dates
    start_date = models.DateTimeField(default=timezone.now, help_text="Course start date")
    end_date = models.DateTimeField(default=datetime(2025, 12, 31, tzinfo=dt_timezone.utc), help_text="Course end date")
    
    # Course settings
    language = models.CharField(max_length=10, default="en", help_text="Course language code")
    self_paced = models.BooleanField(default=True, help_text="Is this a self-paced course?")
    course_image = models.CharField(max_length=255, default="thumbnail_default.jpg", help_text="Course image filename")
    
    # Course duration and effort
    duration_weeks = models.PositiveIntegerField(default=8, help_text="Course duration in weeks")
    weekly_effort = models.CharField(max_length=50, default="2-3 hours per week", help_text="Weekly time commitment")
    
    # Grading policy
    pass_grade = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        default=0.70,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Minimum grade to pass (0.0-1.0)"
    )
    fail_grade = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Grade threshold for failing (0.0-1.0)"
    )
    
    # Course features
    certificate_enabled = models.BooleanField(default=True, help_text="Enable certificate generation")
    discussion_enabled = models.BooleanField(default=True, help_text="Enable discussion forums")
    
    # Advanced modules (stored as JSON)
    advanced_modules = models.JSONField(
        default=list,
        help_text="List of advanced modules to enable"
    )
    
    # Course benefits (stored as JSON)
    course_benefits = models.JSONField(
        default=list,
        help_text="List of benefits students will gain"
    )
    
    # Target audience
    target_audience = models.TextField(
        default="curious learners, students, and professionals",
        help_text="Description of target audience"
    )
    
    # Curriculum data stored as JSON
    curriculum_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Curriculum content stored as JSON"
    )
    
    def __str__(self):
        return self.title
    
    def get_default_advanced_modules(self):
        """Get default advanced modules"""
        return ["lti", "library_content", "poll", "survey"]
    
    def get_default_course_benefits(self):
        """Get default course benefits"""
        return [
            "Understand key concepts and principles",
            "Develop practical skills and knowledge", 
            "Build critical thinking abilities",
            "Apply learning to real-world scenarios"
        ]
    
    def save(self, *args, **kwargs):
        # Set default values if not provided
        if not self.advanced_modules:
            self.advanced_modules = self.get_default_advanced_modules()
        if not self.course_benefits:
            self.course_benefits = self.get_default_course_benefits()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at'] 