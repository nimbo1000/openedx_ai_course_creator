from django.db import migrations
import json
import os
from django.conf import settings


def migrate_file_data_to_jsonfield(apps, schema_editor):
    """Migrate curriculum data from JSON files to the curriculum_data field"""
    Course = apps.get_model('courses', 'Course')
    
    # Get the curriculum files directory
    curriculum_dir = getattr(settings, 'CURRICULUM_FILES_DIR', 'curriculum_files')
    
    # Process each course that has a filename but no curriculum_data
    for course in Course.objects.filter(filename__isnull=False).exclude(filename=''):
        try:
            # Construct the file path
            file_path = os.path.join(curriculum_dir, course.filename)
            
            # Check if the file exists
            if os.path.exists(file_path):
                # Read the JSON file
                with open(file_path, 'r', encoding='utf-8') as f:
                    curriculum_data = json.load(f)
                
                # Update the course with the curriculum data
                course.curriculum_data = curriculum_data
                course.save(update_fields=['curriculum_data'])
                
                print(f"✅ Migrated curriculum data for course: {course.title}")
            else:
                print(f"⚠️  File not found for course: {course.title} - {file_path}")
                
        except Exception as e:
            print(f"❌ Error migrating course {course.title}: {str(e)}")


def reverse_migrate_file_data_to_jsonfield(apps, schema_editor):
    """Reverse migration - convert JSONField data back to files (if needed)"""
    Course = apps.get_model('courses', 'Course')
    curriculum_dir = getattr(settings, 'CURRICULUM_FILES_DIR', 'curriculum_files')
    
    # Create directory if it doesn't exist
    os.makedirs(curriculum_dir, exist_ok=True)
    
    for course in Course.objects.filter(curriculum_data__isnull=False).exclude(curriculum_data={}):
        try:
            # Generate filename if not present
            if not course.filename:
                course.filename = f"curriculum_{course.title.lower().replace(' ', '_')}.json"
                course.save(update_fields=['filename'])
            
            # Write curriculum data to file
            file_path = os.path.join(curriculum_dir, course.filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(course.curriculum_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Reversed migration for course: {course.title}")
            
        except Exception as e:
            print(f"❌ Error in reverse migration for course {course.title}: {str(e)}")


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0003_course_curriculum_data'),
    ]

    operations = [
        migrations.RunPython(
            migrate_file_data_to_jsonfield,
            reverse_migrate_file_data_to_jsonfield
        ),
    ] 