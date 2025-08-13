import os
import json
import tarfile
import tempfile
import re
import uuid
from pathlib import Path
from datetime import datetime
from xml.etree import ElementTree as ET
from xml.dom import minidom
import markdown


class OpenEdXExporter:
    """Export curriculum to Open edX compatible format"""
    
    def __init__(self):
        self.course_title = None
        self.course_description = None
        self.org = "CurriculumBuilder"
        self.course_number = None
        self.run = "2025"
        self.course_id = None
        self.course_model = None  # Store the course model instance
        
    def _clean_course_id(self, title):
        """Clean course title to create valid course ID"""
        # Remove special characters and convert to lowercase
        clean_id = re.sub(r'[^a-zA-Z0-9]', '_', title.lower())
        # Remove multiple underscores
        clean_id = re.sub(r'_+', '_', clean_id)
        # Remove leading/trailing underscores
        clean_id = clean_id.strip('_')
        # Ensure it's not empty and has a reasonable length
        if not clean_id:
            clean_id = 'course'
        if len(clean_id) > 50:
            clean_id = clean_id[:50]
        return clean_id
        
    def _create_course_xml(self):
        """Create the main course.xml file - simple format like the example"""
        course = ET.Element('course')
        course.set('url_name', 'course')
        course.set('org', self.org)
        course.set('course', self.course_number)
        return course
    
    def _create_course_detail_xml(self):
        """Create the detailed course.xml file in course/ directory"""
        course = ET.Element('course')
        course.set('display_name', self.course_title)
        
        # Use course model values if available
        if self.course_model:
            course.set('language', self.course_model.language)
            course.set('start', self.course_model.start_date.strftime('%Y-%m-%dT00:00:00'))
            course.set('course_image', self.course_model.course_image)
        else:
            course.set('language', 'en')
            course.set('start', datetime.now().strftime('%Y-%m-%dT00:00:00'))
            course.set('course_image', 'thumbnail_default.jpg')
        
        # Add chapter references
        if hasattr(self, 'chapter_count') and self.chapter_count > 0:
            for i in range(self.chapter_count):
                chapter = ET.SubElement(course, 'chapter')
                chapter.set('url_name', f'chapter_section_{i}')
        
        return course
    
    def _create_chapter_xml(self, chapter_data, chapter_num):
        """Create chapter XML file"""
        chapter = ET.Element('chapter')
        chapter.set('display_name', chapter_data['topic'])
        
        # Count sequentials for this chapter (max 3 levels)
        sequential_count = self._count_sequentials_for_chapter(chapter_data)
        
        for i in range(sequential_count):
            sequential = ET.SubElement(chapter, 'sequential')
            sequential.set('url_name', f'sequential_subsection_{chapter_num}_{i}')
        
        return chapter
    
    def _count_sequentials_for_chapter(self, chapter_data):
        """Count sequentials needed for a chapter (max 3 levels)"""
        count = 0
        
        # If chapter has content, it needs a sequential
        if chapter_data.get('content'):
            count += 1
        
        # Add sequentials for each subsection
        if chapter_data.get('subtopics'):
            count += len(chapter_data['subtopics'])
        
        return count
    
    def _count_units_for_subsection(self, subsection_data):
        """Count units needed for a subsection"""
        count = 0
        
        # If subsection has content, it needs a unit
        if subsection_data.get('content'):
            count += 1
        
        # Add units for each immediate subtopic
        if subsection_data.get('subtopics'):
            count += len(subsection_data['subtopics'])
        
        return count
    
    def _create_sequential_xml(self, sequential_data, chapter_num, sequential_num):
        """Create sequential XML file"""
        sequential = ET.Element('sequential')
        sequential.set('display_name', sequential_data['topic'])
        
        # Add vertical reference
        vertical = ET.SubElement(sequential, 'vertical')
        vertical.set('url_name', f'vertical_unit_{chapter_num}_{sequential_num}_0')
        
        return sequential
    
    def _create_sequential_xml_with_multiple_units(self, sequential_data, chapter_num, sequential_num, unit_count):
        """Create sequential XML file with multiple units"""
        sequential = ET.Element('sequential')
        sequential.set('display_name', sequential_data['topic'])
        
        # Add vertical references for all units
        for unit_num in range(unit_count):
            vertical = ET.SubElement(sequential, 'vertical')
            vertical.set('url_name', f'vertical_unit_{chapter_num}_{sequential_num}_{unit_num}')
        
        return sequential
    
    def _create_vertical_xml(self, vertical_data, chapter_num, sequential_num, unit_num=0):
        """Create vertical XML file"""
        vertical = ET.Element('vertical')
        vertical.set('display_name', vertical_data['topic'])
        
        # Add HTML content reference
        html = ET.SubElement(vertical, 'html')
        html.set('url_name', f'html_{vertical_data["html_id"]}')
        
        return vertical
    
    def _create_html_xml(self, html_id):
        """Create HTML XML file"""
        html = ET.Element('html')
        html.set('display_name', 'Content')
        html.set('filename', f'html_{html_id}')
        return html
    
    def _create_html_content(self, content_data):
        """Create HTML content for Open edX"""
        # Get the raw content
        raw_content = content_data['content']
        
        # Convert markdown to HTML using the markdown library
        # Configure markdown with common extensions for better formatting
        md = markdown.Markdown(extensions=[
            'markdown.extensions.fenced_code',  # For code blocks
            'markdown.extensions.tables',       # For tables
            'markdown.extensions.nl2br',        # Convert newlines to <br>
            'markdown.extensions.sane_lists',   # Better list handling
            'markdown.extensions.toc',          # Table of contents
            'markdown.extensions.codehilite',   # Syntax highlighting
        ])
        
        # Convert markdown to HTML
        html_content_raw = md.convert(raw_content)
        
        # Create HTML content with styling like the example
        html_content = f"""<div class='unit-content' style='border: 1px solid #ddd; border-radius: 8px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
    <h2 style='font-weight: bold; color: #333; margin-bottom: 15px;'>{content_data['topic']}</h2>
    {html_content_raw}
</div>"""
        
        return html_content
    
    def _create_html_content_with_nested_content(self, content_data):
        """Create HTML content for Open edX with nested content flattened"""
        # Get the raw content
        raw_content = content_data['content']
        
        # If there are nested subtopics, flatten them into the content
        if content_data.get('subtopics'):
            nested_content = self._flatten_nested_content(content_data['subtopics'])
            raw_content += "\n\n" + nested_content
        
        # Convert markdown to HTML using the markdown library
        md = markdown.Markdown(extensions=[
            'markdown.extensions.fenced_code',
            'markdown.extensions.tables',
            'markdown.extensions.nl2br',
            'markdown.extensions.sane_lists',
            'markdown.extensions.toc',
            'markdown.extensions.codehilite',
        ])
        
        # Convert markdown to HTML
        html_content_raw = md.convert(raw_content)
        
        # Create HTML content with styling like the example
        html_content = f"""<div class='unit-content' style='border: 1px solid #ddd; border-radius: 8px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
    <h2 style='font-weight: bold; color: #333; margin-bottom: 15px;'>{content_data['topic']}</h2>
    {html_content_raw}
</div>"""
        
        return html_content
    
    def _flatten_nested_content(self, subtopics):
        """Flatten nested subtopics into a single content string"""
        content_parts = []
        
        for subtopic in subtopics:
            # Add the subtopic title
            content_parts.append(f"## {subtopic['topic']}")
            
            # Add the subtopic content
            if subtopic.get('content'):
                content_parts.append(subtopic['content'])
            
            # Recursively flatten deeper levels
            if subtopic.get('subtopics'):
                nested_content = self._flatten_nested_content(subtopic['subtopics'])
                if nested_content:
                    content_parts.append(nested_content)
        
        return "\n\n".join(content_parts)
    
    def _create_about_files(self):
        """Create about directory files"""
        # Use course model values if available, otherwise use defaults
        if self.course_model:
            course_benefits = self.course_model.course_benefits
            target_audience = self.course_model.target_audience
            weekly_effort = self.course_model.weekly_effort
            duration_weeks = self.course_model.duration_weeks
        else:
            course_benefits = [
                "Understand key concepts and principles",
                "Develop practical skills and knowledge",
                "Build critical thinking abilities",
                "Apply learning to real-world scenarios"
            ]
            target_audience = "curious learners, students, and professionals"
            weekly_effort = "2-3 hours per week"
            duration_weeks = 8
        
        # Generate benefits HTML
        benefits_html = ""
        for benefit in course_benefits:
            benefits_html += f"    <li>{benefit}</li>\n"
        
        about_files = {
            'overview.html': f"""<section>
  <h2>{self.course_title}</h2>
  
  <h3>Course Overview</h3>
  <p>
    {self.course_description or f"Welcome to {self.course_title}! This course provides a comprehensive overview of the topic."}
  </p>

  <h3>What You'll Gain</h3>
  <ul>
{benefits_html}  </ul>

  <h3>Who Should Join?</h3>
  <p>
    This course is designed for <strong>{target_audience}</strong> who wish to expand their knowledge. No prior background is required—just an eagerness to learn!
  </p>
</section>""",
            'short_description.html': f"<p>{self.course_title}</p>",
            'effort.html': f"<p>{weekly_effort}</p>",
            'duration.html': f"<p>{duration_weeks} weeks</p>"
        }
        return about_files
    
    def _create_policy_files(self):
        """Create policy files"""
        # Use course model values if available, otherwise use defaults
        if self.course_model:
            advanced_modules = self.course_model.advanced_modules
            cert_enabled = self.course_model.certificate_enabled
            discussion_enabled = self.course_model.discussion_enabled
            language = self.course_model.language
            start_date = self.course_model.start_date.strftime('%Y-%m-%dT00:00:00')
            end_date = self.course_model.end_date.strftime('%Y-%m-%dT00:00:00')
            self_paced = self.course_model.self_paced
            pass_grade = float(self.course_model.pass_grade)
            fail_grade = float(self.course_model.fail_grade)
            course_image = self.course_model.course_image
        else:
            advanced_modules = ["lti", "library_content", "poll", "survey"]
            cert_enabled = True
            discussion_enabled = True
            language = "en"
            start_date = datetime.now().strftime('%Y-%m-%dT00:00:00')
            end_date = "2025-12-31T00:00:00"
            self_paced = True
            pass_grade = 0.7
            fail_grade = 0.0
            course_image = "thumbnail_default.jpg"
        
        # Build tabs based on enabled features
        tabs = [
            {"name": "Course", "type": "courseware"}
        ]
        if discussion_enabled:
            tabs.append({"name": "Discussion", "type": "discussion"})
        tabs.extend([
            {"name": "Progress", "type": "progress"},
            {"name": "Dates", "type": "dates"}
        ])
        
        policy_data = {
            "advanced_modules": advanced_modules,
            "cert_html_view_enabled": cert_enabled,
            "discussion_topics": {
                "General": {"id": "course"}
            } if discussion_enabled else {},
            "display_name": self.course_title,
            "language": language,
            "start": start_date,
            "end": end_date,
            "self_paced": self_paced,
            "tabs": tabs,
            "grading_policy": {
                "GRADER": [
                    {
                        "type": "Final",
                        "min_count": 1,
                        "drop_count": 0,
                        "short_label": "FN",
                        "weight": 1.0
                    }
                ],
                "GRADE_CUTOFFS": {
                    "Pass": pass_grade,
                    "Fail": fail_grade
                }
            },
            "course_image": course_image
        }
        
        assets_data = {
            "assets": [],
            "metadata": {
                "display_name": self.course_title,
                "thumbnail_location": course_image
            }
        }
        
        return {
            'policy.json': policy_data,
            'assets.json': assets_data
        }
    
    def _process_curriculum_for_openedx(self, subtopics, course_dir, chapter_num):
        """Process curriculum following Open edX 3-level structure"""
        sequential_num = 0
        
        for i, item in enumerate(subtopics):
            # If this is a chapter with content, create a sequential for the chapter content
            if item.get('content'):
                # Create HTML content for chapter
                html_id = str(uuid.uuid4()).replace('-', '')
                item_with_html_id = item.copy()
                item_with_html_id['html_id'] = html_id
                
                # Create vertical XML for chapter content
                vertical_xml = self._create_vertical_xml(item_with_html_id, chapter_num, sequential_num)
                vertical_xml_str = minidom.parseString(ET.tostring(vertical_xml)).toprettyxml(indent="  ")
                with open(course_dir / 'vertical' / f'vertical_unit_{chapter_num}_{sequential_num}_0.xml', 'w', encoding='utf-8') as f:
                    f.write(vertical_xml_str)
                
                # Create HTML XML
                html_xml = self._create_html_xml(html_id)
                html_xml_str = minidom.parseString(ET.tostring(html_xml)).toprettyxml(indent="  ")
                with open(course_dir / 'html' / f'html_{html_id}.xml', 'w', encoding='utf-8') as f:
                    f.write(html_xml_str)
                
                # Create HTML content
                html_content = self._create_html_content(item)
                with open(course_dir / 'html' / f'html_{html_id}.html', 'w', encoding='utf-8') as f:
                    f.write(html_content)
                
                # Create sequential XML for chapter content
                sequential_xml = self._create_sequential_xml(item, chapter_num, sequential_num)
                sequential_xml_str = minidom.parseString(ET.tostring(sequential_xml)).toprettyxml(indent="  ")
                with open(course_dir / 'sequential' / f'sequential_subsection_{chapter_num}_{sequential_num}.xml', 'w', encoding='utf-8') as f:
                    f.write(sequential_xml_str)
                
                sequential_num += 1
            
            # Process subsections (level 2) with multiple units per subsection
            if item.get('subtopics'):
                for j, subsection in enumerate(item['subtopics']):
                    # Count units needed for this subsection
                    unit_count = self._count_units_for_subsection(subsection)
                    
                    # Create sequential XML for subsection with multiple units
                    sequential_xml = self._create_sequential_xml_with_multiple_units(subsection, chapter_num, sequential_num, unit_count)
                    sequential_xml_str = minidom.parseString(ET.tostring(sequential_xml)).toprettyxml(indent="  ")
                    with open(course_dir / 'sequential' / f'sequential_subsection_{chapter_num}_{sequential_num}.xml', 'w', encoding='utf-8') as f:
                        f.write(sequential_xml_str)
                    
                    # Create units for this subsection
                    unit_num = 0
                    
                    # Unit 1: Subsection content (if it exists)
                    if subsection.get('content'):
                        html_id = str(uuid.uuid4()).replace('-', '')
                        subsection_with_html_id = subsection.copy()
                        subsection_with_html_id['html_id'] = html_id
                        
                        # Create vertical XML for subsection content
                        vertical_xml = self._create_vertical_xml(subsection_with_html_id, chapter_num, sequential_num, unit_num)
                        vertical_xml_str = minidom.parseString(ET.tostring(vertical_xml)).toprettyxml(indent="  ")
                        with open(course_dir / 'vertical' / f'vertical_unit_{chapter_num}_{sequential_num}_{unit_num}.xml', 'w', encoding='utf-8') as f:
                            f.write(vertical_xml_str)
                        
                        # Create HTML XML
                        html_xml = self._create_html_xml(html_id)
                        html_xml_str = minidom.parseString(ET.tostring(html_xml)).toprettyxml(indent="  ")
                        with open(course_dir / 'html' / f'html_{html_id}.xml', 'w', encoding='utf-8') as f:
                            f.write(html_xml_str)
                        
                        # Create HTML content
                        html_content = self._create_html_content(subsection)
                        with open(course_dir / 'html' / f'html_{html_id}.html', 'w', encoding='utf-8') as f:
                            f.write(html_content)
                        
                        unit_num += 1
                    
                    # Additional units: One for each immediate subtopic (with deeper content flattened)
                    if subsection.get('subtopics'):
                        for k, subtopic in enumerate(subsection['subtopics']):
                            html_id = str(uuid.uuid4()).replace('-', '')
                            subtopic_with_html_id = subtopic.copy()
                            subtopic_with_html_id['html_id'] = html_id
                            
                            # Create vertical XML for subtopic
                            vertical_xml = self._create_vertical_xml(subtopic_with_html_id, chapter_num, sequential_num, unit_num)
                            vertical_xml_str = minidom.parseString(ET.tostring(vertical_xml)).toprettyxml(indent="  ")
                            with open(course_dir / 'vertical' / f'vertical_unit_{chapter_num}_{sequential_num}_{unit_num}.xml', 'w', encoding='utf-8') as f:
                                f.write(vertical_xml_str)
                            
                            # Create HTML XML
                            html_xml = self._create_html_xml(html_id)
                            html_xml_str = minidom.parseString(ET.tostring(html_xml)).toprettyxml(indent="  ")
                            with open(course_dir / 'html' / f'html_{html_id}.xml', 'w', encoding='utf-8') as f:
                                f.write(html_xml_str)
                            
                            # Create HTML content (flatten deeper levels if they exist)
                            html_content = self._create_html_content_with_nested_content(subtopic)
                            with open(course_dir / 'html' / f'html_{html_id}.html', 'w', encoding='utf-8') as f:
                                f.write(html_content)
                            
                            unit_num += 1
                    
                    sequential_num += 1
    
    def export_to_openedx(self, curriculum_data, course_title, course_description=None, course_model=None):
        """Export curriculum to Open edX format"""
        self.course_title = course_title
        self.course_description = course_description or f"Course on {course_title}"
        self.course_model = course_model
        
        # Use course model values if available, otherwise use defaults
        if course_model:
            self.org = course_model.organization
            self.run = course_model.course_run
        else:
            self.org = "CurriculumBuilder"
            self.run = "2025"
            
        self.course_number = self._clean_course_id(course_title)
        self.course_id = f"course-v1:{self.org}+{self.course_number}+{self.run}"
        
        # Count chapters for course.xml
        self.chapter_count = len(curriculum_data.get('subtopics', []))
        
        # Create temporary directory for export
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create course directory structure (use course ID for directory name)
            # Replace colons with underscores for Windows compatibility
            course_dir_name = self.course_id.replace(':', '_')
            course_dir = temp_path / course_dir_name
            course_dir.mkdir()
            
            # Create course.xml (root)
            course_xml = self._create_course_xml()
            course_xml_str = minidom.parseString(ET.tostring(course_xml)).toprettyxml(indent="  ")
            with open(course_dir / 'course.xml', 'w', encoding='utf-8') as f:
                f.write(course_xml_str)
            
            # Create all directories with .keep files
            directories = [
                'chapter', 'sequential', 'vertical', 'html', 'about', 
                'assets', 'course', 'policies', 'static', 'video', 
                'info', 'problem'
            ]
            
            for dir_name in directories:
                dir_path = course_dir / dir_name
                dir_path.mkdir()
                # Create .keep file
                with open(dir_path / '.keep', 'w') as f:
                    f.write('')
            
            # Create policies/2025_v1 directory
            policies_version_dir = course_dir / 'policies' / f'{self.run}_v1'
            policies_version_dir.mkdir(parents=True)
            with open(policies_version_dir / '.keep', 'w') as f:
                f.write('')
            
            # Create course/course.xml
            course_detail_xml = self._create_course_detail_xml()
            course_detail_xml_str = minidom.parseString(ET.tostring(course_detail_xml)).toprettyxml(indent="  ")
            with open(course_dir / 'course' / 'course.xml', 'w', encoding='utf-8') as f:
                f.write(course_detail_xml_str)
            
            # Create about files
            about_files = self._create_about_files()
            for filename, content in about_files.items():
                with open(course_dir / 'about' / filename, 'w', encoding='utf-8') as f:
                    f.write(content)
            
            # Create policy files
            policy_files = self._create_policy_files()
            for filename, data in policy_files.items():
                with open(course_dir / 'policies' / filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)
            
            # Process curriculum following Open edX 3-level structure
            if curriculum_data.get('subtopics'):
                for i, chapter in enumerate(curriculum_data['subtopics']):
                    # Create chapter XML
                    chapter_xml = self._create_chapter_xml(chapter, i)
                    chapter_xml_str = minidom.parseString(ET.tostring(chapter_xml)).toprettyxml(indent="  ")
                    with open(course_dir / 'chapter' / f'chapter_section_{i}.xml', 'w', encoding='utf-8') as f:
                        f.write(chapter_xml_str)
                    
                    # Process this chapter following Open edX structure
                    self._process_curriculum_for_openedx([chapter], course_dir, i)
            
            # Create tarball with the correct course ID name
            tarball_path = temp_path / f'{self.course_id}.tar.gz'
            with tarfile.open(tarball_path, 'w:gz') as tar:
                # Add the course directory with the correct arcname (course ID)
                tar.add(course_dir, arcname=self.course_id)
            
            # Read the tarball content
            with open(tarball_path, 'rb') as f:
                tarball_content = f.read()
            
            return tarball_content, f'{self.course_id}.tar.gz' 