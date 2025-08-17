import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

def generate_visual(prompt, size="1024x1024"):
    """
    Generate an image from Groq API with enhanced prompts for storybook illustrations.
    """
    try:
        # Enhance prompt for storybook-style illustrations
        enhanced_prompt = f"Children's storybook illustration: {prompt}. Colorful, friendly, cartoon-style artwork suitable for children. High quality, detailed illustration."
        
        url = "https://api.groq.ai/v1/images/generate"
        headers = {"Authorization": f"Bearer {API_KEY}"}
        width, height = map(int, size.split("x"))
        payload = {"prompt": enhanced_prompt, "width": width, "height": height}

        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        if "images" not in data or not data["images"]:
            print("No image returned from Groq API")
            return None

        image_bytes = base64.b64decode(data["images"][0])
        image_path = f"generated_{abs(hash(prompt))}.png"
        with open(image_path, "wb") as f:
            f.write(image_bytes)

        return image_path

    except Exception as e:
        print("Error generating visual:", e)
        return None