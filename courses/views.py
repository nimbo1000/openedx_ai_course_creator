from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.conf import settings
import json

from .models import Course
from .forms import CourseCreationForm, AIPromptForm, CourseSettingsForm
from .services import CurriculumService
from .exporters import OpenEdXExporter


class CourseListView(ListView):
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Add AI service status
        context['ai_service_enabled'] = settings.AI_SERVICE_ENABLED
        
        return context


class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.get_object()
        
        # Get curriculum data from JSONField
        curriculum_data = course.curriculum_data or {}
        context['curriculum_data'] = curriculum_data
        context['curriculum_json'] = json.dumps(curriculum_data, indent=2) if curriculum_data else '{}'
        
        # Add AI service status
        context['ai_service_enabled'] = settings.AI_SERVICE_ENABLED
        
        # Add AI form
        context['ai_form'] = AIPromptForm()
        
        return context


class CourseCreateView(CreateView):
    model = Course
    form_class = CourseCreationForm
    template_name = 'courses/course_form.html'
    success_url = reverse_lazy('course_list')
    
    def form_valid(self, form):
        # Check if AI service is configured
        if not settings.AI_SERVICE_ENABLED:
            messages.error(self.request, 'AI service is not configured. Please set AI_API_KEY environment variable.')
            return self.form_invalid(form)
        
        # Get additional form data
        topic_description = self.request.POST.get('topic_description', '')
        max_depth = int(self.request.POST.get('max_depth', 3))
        importance_threshold = int(self.request.POST.get('importance_threshold', 7))
        
        # Create course instance
        course = form.save(commit=False)
        
        try:
            # Generate curriculum
            service = CurriculumService()
            curriculum_data = service.build_curriculum(
                topic=course.title,
                topic_description=topic_description,
                max_depth=max_depth,
                importance_threshold=importance_threshold
            )
            
            # Store curriculum data in JSONField
            course.curriculum_data = curriculum_data
            
            # Generate filename for backward compatibility
            course.filename = f"curriculum_{course.title.lower().replace(' ', '_')}.json"
            
            # Save course
            course.save()
            
            messages.success(self.request, f'Course "{course.title}" created successfully!')
            return super().form_valid(form)
            
        except Exception as e:
            messages.error(self.request, f'Failed to create course: {str(e)}')
            return self.form_invalid(form)





@csrf_exempt
def modify_curriculum_ai(request, course_id):
    """Handle AI-powered curriculum modifications"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    # Check if AI service is configured
    if not settings.AI_SERVICE_ENABLED:
        return JsonResponse({'error': 'AI service is not configured. Please set AI_API_KEY environment variable.'}, status=503)
    
    try:
        data = json.loads(request.body)
        prompt = data.get('prompt', '')
        action = data.get('action', 'modify')
        
        if not prompt:
            return JsonResponse({'error': 'Prompt is required'}, status=400)
        
        # Get course
        course = get_object_or_404(Course, id=course_id)
        
        # Get current curriculum from JSONField
        curriculum_data = course.curriculum_data or {}
        
        if not curriculum_data:
            return JsonResponse({'error': 'Curriculum not found'}, status=404)
        
        # Modify with AI
        service = CurriculumService()
        modified_curriculum = service.modify_curriculum_with_ai(curriculum_data, prompt, action)
        
        # Save modified curriculum to JSONField
        course.curriculum_data = modified_curriculum
        course.save(update_fields=['curriculum_data'])
        
        return JsonResponse({
            'success': True,
            'message': 'Curriculum modified successfully',
            'curriculum': modified_curriculum
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)





@csrf_exempt
def save_curriculum_manual(request, course_id):
    """Save manually edited curriculum"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        curriculum_data = data.get('curriculum', {})
        
        if not curriculum_data:
            return JsonResponse({'error': 'Curriculum data is required'}, status=400)
        
        # Get course
        course = get_object_or_404(Course, id=course_id)
        
        # Save curriculum to JSONField
        course.curriculum_data = curriculum_data
        course.save(update_fields=['curriculum_data'])
        
        return JsonResponse({
            'success': True,
            'message': 'Curriculum saved successfully'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)





def export_to_openedx(request, course_id):
    """Export course to Open edX format"""
    try:
        course = get_object_or_404(Course, id=course_id)
        
        # Get curriculum data from JSONField
        curriculum_data = course.curriculum_data or {}
        
        if not curriculum_data:
            messages.error(request, 'Curriculum data not found.')
            return redirect('course_detail', pk=course_id)
        
        # Export to Open edX format
        exporter = OpenEdXExporter()
        tarball_content, filename = exporter.export_to_openedx(
            curriculum_data, 
            course.title, 
            course.description,
            course  # Pass the course model
        )
        
        # Return the tarball as a download
        from django.http import HttpResponse
        response = HttpResponse(tarball_content, content_type='application/gzip')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
        
    except Exception as e:
        messages.error(request, f'Export failed: {str(e)}')
        return redirect('course_detail', pk=course_id)





class CourseSettingsView(UpdateView):
    """View for editing course settings"""
    model = Course
    form_class = CourseSettingsForm
    template_name = 'courses/course_settings.html'
    
    def get_success_url(self):
        return reverse_lazy('course_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Course settings updated successfully!')
        return super().form_valid(form) 