from django import forms
from .models import Course
import json


class CourseCreationForm(forms.ModelForm):
    """Form for creating new courses"""
    topic_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        help_text="Describe the topic you want to create a curriculum for"
    )
    max_depth = forms.IntegerField(
        min_value=1, 
        max_value=5, 
        initial=3,
        help_text="Maximum depth of subtopics (1-5)"
    )
    importance_threshold = forms.IntegerField(
        min_value=1, 
        max_value=10, 
        initial=3,
        help_text="Minimum importance level for subtopics (1-10)"
    )
    
    class Meta:
        model = Course
        fields = [
            'title', 'description', 'organization', 'course_run', 
            'start_date', 'end_date', 'language', 'self_paced', 'course_image',
            'duration_weeks', 'weekly_effort', 'pass_grade', 'fail_grade',
            'certificate_enabled', 'discussion_enabled', 'advanced_modules',
            'course_benefits', 'target_audience'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'advanced_modules': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter modules as JSON array, e.g.: ["lti", "library_content", "poll", "survey"]'}),
            'course_benefits': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter benefits as JSON array, e.g.: ["Understand key concepts", "Develop practical skills"]'}),
            'target_audience': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set default values for JSON fields
        if not self.instance.pk:  # Only for new courses
            self.fields['advanced_modules'].initial = json.dumps(["lti", "library_content", "poll", "survey"], indent=2)
            self.fields['course_benefits'].initial = json.dumps([
                "Understand key concepts and principles",
                "Develop practical skills and knowledge", 
                "Build critical thinking abilities",
                "Apply learning to real-world scenarios"
            ], indent=2)
    
    def clean_advanced_modules(self):
        """Clean and validate advanced_modules JSON field"""
        data = self.cleaned_data['advanced_modules']
        try:
            if isinstance(data, str):
                return json.loads(data)
            return data
        except json.JSONDecodeError:
            raise forms.ValidationError("Please enter a valid JSON array")
    
    def clean_course_benefits(self):
        """Clean and validate course_benefits JSON field"""
        data = self.cleaned_data['course_benefits']
        try:
            if isinstance(data, str):
                return json.loads(data)
            return data
        except json.JSONDecodeError:
            raise forms.ValidationError("Please enter a valid JSON array")


class AIPromptForm(forms.Form):
    """Form for AI-powered curriculum modifications"""
    prompt = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        help_text="Describe what changes you want to make to the curriculum"
    )
    action = forms.ChoiceField(
        choices=[
            ('modify', 'Modify existing content'),
            ('expand', 'Expand on a topic'),
            ('reorganize', 'Reorganize structure'),
            ('improve', 'Improve content quality'),
        ],
        initial='modify',
        help_text="Type of modification to perform"
    )


class CourseSettingsForm(forms.ModelForm):
    """Form for editing course settings"""
    
    class Meta:
        model = Course
        fields = [
            'organization', 'course_run', 'start_date', 'end_date', 
            'language', 'self_paced', 'course_image', 'duration_weeks', 
            'weekly_effort', 'pass_grade', 'fail_grade', 'certificate_enabled', 
            'discussion_enabled', 'advanced_modules', 'course_benefits', 
            'target_audience'
        ]
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'advanced_modules': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter modules as JSON array, e.g.: ["lti", "library_content", "poll", "survey"]'}),
            'course_benefits': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter benefits as JSON array, e.g.: ["Understand key concepts", "Develop practical skills"]'}),
            'target_audience': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Format JSON fields for display
        if self.instance.pk:
            if self.instance.advanced_modules:
                self.fields['advanced_modules'].initial = json.dumps(self.instance.advanced_modules, indent=2)
            if self.instance.course_benefits:
                self.fields['course_benefits'].initial = json.dumps(self.instance.course_benefits, indent=2)
    
    def clean_advanced_modules(self):
        """Clean and validate advanced_modules JSON field"""
        data = self.cleaned_data['advanced_modules']
        try:
            if isinstance(data, str):
                return json.loads(data)
            return data
        except json.JSONDecodeError:
            raise forms.ValidationError("Please enter a valid JSON array")
    
    def clean_course_benefits(self):
        """Clean and validate course_benefits JSON field"""
        data = self.cleaned_data['course_benefits']
        try:
            if isinstance(data, str):
                return json.loads(data)
            return data
        except json.JSONDecodeError:
            raise forms.ValidationError("Please enter a valid JSON array")


class OpenEdXExportForm(forms.Form):
    """Form for Open edX export configuration"""
    organization = forms.CharField(
        max_length=50,
        initial="CurriculumBuilder",
        help_text="Organization identifier (e.g., MyUniversity, MyCompany)"
    )
    course_number = forms.CharField(
        max_length=50,
        help_text="Course number/code (e.g., CS101, MATH101)"
    )
    run = forms.CharField(
        max_length=20,
        initial="2025",
        help_text="Course run/term (e.g., Fall2025, Spring2026)"
    )
    course_title = forms.CharField(
        max_length=200,
        help_text="Display name for the course"
    )
    course_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        help_text="Course description (optional)"
    ) 