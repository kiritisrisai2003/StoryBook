import os
import requests
from dotenv import load_dotenv
import json

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")  # You'll need this for images

def generate_story_from_idea(story_idea, target_pages=6):
    """
    Generate a complete children's story from a brief idea using Groq API
    """
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        prompt = f"""
        Create a complete children's story based on this idea: "{story_idea}"
        
        Requirements:
        - Write a engaging children's story with {target_pages} distinct scenes/chapters
        - Each scene should be 2-3 paragraphs long
        - Use simple, age-appropriate language
        - Include dialogue and descriptive details
        - Make it adventurous and exciting for children
        - End with a positive, satisfying conclusion
        - Separate each scene with "---SCENE_BREAK---"
        
        Story idea: {story_idea}
        """
        
        payload = {
            "model": "llama3-8b-8192",  # or "mixtral-8x7b-32768"
            "messages": [
                {
                    "role": "system", 
                    "content": "You are a creative children's book author who writes engaging, imaginative stories."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.8
        }
        
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        story = data['choices'][0]['message']['content']
        
        # Split story into scenes
        scenes = [scene.strip() for scene in story.split("---SCENE_BREAK---") if scene.strip()]
        
        return scenes
        
    except Exception as e:
        print(f"Error generating story: {e}")
        # Fallback: create basic story from idea
        return create_fallback_story(story_idea)

def create_fallback_story(idea):
    """Fallback story creation if API fails"""
    scenes = [
        f"Once upon a time, there was an adventure that began like this: {idea}",
        "Our brave hero faced the first challenge with courage and determination.",
        "Along the way, they met helpful friends who joined the journey.",
        "Together, they overcame the biggest obstacle through teamwork and cleverness.",
        "In the end, everyone learned valuable lessons about friendship and bravery.",
        "And they all lived happily ever after, ready for their next adventure!"
    ]
    return scenes