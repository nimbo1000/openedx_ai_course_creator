import openai
import json
import time
import os
from django.conf import settings
from pathlib import Path


class CurriculumService:
    def __init__(self):
        # Check if AI service is configured
        if not settings.AI_SERVICE_ENABLED:
            raise ValueError("AI service is not configured. Please set AI_API_KEY environment variable.")
        
        self.client = openai.OpenAI(
            api_key=settings.AI_API_KEY,
            base_url=settings.AI_BASE_URL
        )
        self.model = settings.AI_MODEL
        self.curriculum_dir = settings.CURRICULUM_FILES_DIR
        self.curriculum_dir.mkdir(exist_ok=True)
    
    def generate_subtopics(self, topic, topic_description=None, current_curriculum=None):
        """Generate subtopics with importance scores for a given topic"""
        print(f"generate_subtopics {topic}")
        time.sleep(1.2)  # Avoid rate limits
        
        topic_description_text = f"Goals of the course are '{topic_description}'" if topic_description else ''
        
        # Build context from current curriculum
        context_text = ""
        if current_curriculum:
            context_text = self._build_curriculum_context(current_curriculum, topic)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "You are a curriculum designer. Output JSON only."},
                    {"role": "user", "content": f"""
                    Break down the topic '{topic}' into 3-7 essential subtopics. 
                    {topic_description_text}
                    
                    {context_text}
                    
                    For each subtopic:
                    1. Assign an importance score (1-10) where:
                       - 1-3: Beginner (fundamental concepts)
                       - 4-6: Intermediate (requires foundation)
                       - 7-10: Advanced (specialized knowledge)
                    2. Avoid duplicating topics already covered in the course
                    3. Consider what learners already know from previous topics
                    4. Output JSON format: {{"subtopics": [{{"subtopic": "...", "importance": N}}]}}
                    """}
                ],
                max_tokens=800
            )
            print(response)
            result = json.loads(response.choices[0].message.content)
            print(result)
            return result["subtopics"]
        except Exception as e:
            print(f"⚠️ Error generating subtopics for '{topic}': {str(e)}")
            return []
    
    def _build_curriculum_context(self, curriculum, current_topic):
        """Build context string from current curriculum structure"""
        if not curriculum or not isinstance(curriculum, dict):
            return ""
        
        context_parts = []
        
        # Add main topic
        if 'topic' in curriculum:
            context_parts.append(f"Main Course Topic: {curriculum['topic']}")
        
        # Add existing subtopics (recursively)
        if 'subtopics' in curriculum and curriculum['subtopics']:
            context_parts.append("Existing Course Structure:")
            context_parts.extend(self._format_curriculum_tree(curriculum['subtopics'], 0))
        
        # Add note about current topic being expanded
        context_parts.append(f"\nYou are now expanding the topic: '{current_topic}'")
        context_parts.append("Please ensure new subtopics complement the existing structure and avoid duplication.")
        
        return "\n".join(context_parts)
    
    def _format_curriculum_tree(self, subtopics, depth):
        """Format curriculum tree for context"""
        lines = []
        indent = "  " * depth
        
        for i, subtopic in enumerate(subtopics, 1):
            if isinstance(subtopic, dict):
                topic_name = subtopic.get('topic', 'Unknown Topic')
                importance = subtopic.get('importance', 'N/A')
                lines.append(f"{indent}{i}. {topic_name} (Importance: {importance})")
                
                # Add nested subtopics
                if 'subtopics' in subtopic and subtopic['subtopics']:
                    lines.extend(self._format_curriculum_tree(subtopic['subtopics'], depth + 1))
        
        return lines
    
    def generate_content(self, topic, current_curriculum=None):
        """Generate learning content for a topic"""
        print(f"generate_content {topic}")
        time.sleep(1.2)  # Avoid rate limits
        
        # Build context from current curriculum
        context_text = ""
        if current_curriculum:
            context_text = self._build_content_context(current_curriculum, topic)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert educator. Explain concepts clearly and concisely."},
                    {"role": "user", "content": f"""
                    Create a professional yet easy-to-understand explanation of: '{topic}'
                    
                    {context_text}
                    
                    - Target: College-level learners
                    - Format: 2-3 paragraph conceptual overview
                    - Include: Key principles and real-world applications
                    - Build on concepts already covered in the course
                    - Avoid repeating information from previous topics
                    """}
                ],
                max_tokens=400
            )
            print(response)
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️ Error generating content for '{topic}': {str(e)}")
            return "Content unavailable"
    
    def _build_content_context(self, curriculum, current_topic):
        """Build context string for content generation"""
        if not curriculum or not isinstance(curriculum, dict):
            return ""
        
        context_parts = []
        
        # Add main topic
        if 'topic' in curriculum:
            context_parts.append(f"Course: {curriculum['topic']}")
        
        # Add relevant existing topics (focus on immediate prerequisites)
        if 'subtopics' in curriculum and curriculum['subtopics']:
            relevant_topics = self._find_relevant_topics(curriculum['subtopics'], current_topic)
            if relevant_topics:
                context_parts.append("Related topics already covered:")
                for topic in relevant_topics:
                    context_parts.append(f"- {topic}")
        
        # Add note about building on existing knowledge
        if context_parts:
            context_parts.append(f"\nYou are explaining: '{current_topic}'")
            context_parts.append("Build on the concepts already covered and avoid repeating basic information.")
        
        return "\n".join(context_parts)
    
    def _find_relevant_topics(self, subtopics, current_topic, max_depth=2):
        """Find topics that are relevant to the current topic"""
        relevant_topics = []
        
        def extract_topics(items, depth=0):
            if depth >= max_depth:
                return
            
            for item in items:
                if isinstance(item, dict) and 'topic' in item:
                    topic_name = item['topic']
                    # Skip the current topic itself
                    if topic_name.lower() != current_topic.lower():
                        relevant_topics.append(topic_name)
                    
                    # Recursively check subtopics
                    if 'subtopics' in item and item['subtopics']:
                        extract_topics(item['subtopics'], depth + 1)
        
        extract_topics(subtopics)
        return relevant_topics[:5]  # Limit to 5 most relevant topics
    
    def build_curriculum(self, topic, topic_description=None, current_depth=0, max_depth=3, importance_threshold=7, current_curriculum=None):
        """Recursively build curriculum tree"""
        # Generate content for current node with curriculum context
        node = {
            "topic": topic,
            "content": self.generate_content(topic, current_curriculum),
            "depth": current_depth,
            "importance": None,
            "subtopics": []
        }
        
        # Stop recursion if max depth reached
        if current_depth >= max_depth:
            return node
        
        # Generate subtopics with current curriculum context
        subtopics = self.generate_subtopics(topic, topic_description=topic_description, current_curriculum=current_curriculum)
        for st in subtopics:
            if st["importance"] <= importance_threshold:
                child = self.build_curriculum(
                    topic=st["subtopic"],
                    current_depth=current_depth + 1,
                    max_depth=max_depth,
                    importance_threshold=importance_threshold,
                    current_curriculum=current_curriculum  # Pass the same context to maintain consistency
                )
                child["importance"] = st["importance"]
                node["subtopics"].append(child)
        
        return node
    
    def modify_curriculum_with_ai(self, curriculum_data, prompt, action):
        """Modify existing curriculum using AI"""
        time.sleep(1.2)  # Avoid rate limits
        
        try:
            # Convert curriculum to string for AI processing
            curriculum_str = json.dumps(curriculum_data, indent=2)
            
            action_instructions = {
                'modify': 'Modify the existing content and structure based on the user request',
                'expand': 'Add new subtopics and expand existing content',
                'reorganize': 'Reorganize the structure and flow of topics',
                'improve': 'Improve explanations and make content more engaging'
            }
            
            response = self.client.chat.completions.create(
                model=self.model,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": f"You are a curriculum designer. {action_instructions.get(action, '')} Return the modified curriculum in the same JSON structure."},
                    {"role": "user", "content": f"""
                    Here is the current curriculum:
                    {curriculum_str}
                    
                    User request: {prompt}
                    Action: {action}
                    
                    Please modify the curriculum according to the user's request while maintaining the same JSON structure.
                    Return the complete modified curriculum as JSON.
                    """}
                ],
                max_tokens=2000
            )
            
            modified_curriculum = json.loads(response.choices[0].message.content)
            return modified_curriculum
            
        except Exception as e:
            print(f"⚠️ Error modifying curriculum: {str(e)}")
            return curriculum_data
    
 