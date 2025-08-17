import os
import requests
import base64
from PIL import Image
import io
from dotenv import load_dotenv

load_dotenv()
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

def generate_image_huggingface(prompt, style="children's book illustration"):
    """
    Generate images using Hugging Face's Stable Diffusion API
    """
    try:
        # Enhanced prompt for children's book style
        full_prompt = f"{style}, {prompt}, colorful, friendly, cartoon style, high quality artwork, suitable for children"
        
        API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
        
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "num_inference_steps": 20,
                "guidance_scale": 7.5,
                "width": 768,
                "height": 768
            }
        }
        
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            # Save image
            image_filename = f"story_image_{abs(hash(prompt))}.png"
            with open(image_filename, "wb") as f:
                f.write(response.content)
            return image_filename
        else:
            print(f"Image generation failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Error generating image: {e}")
        return None

def generate_placeholder_image(prompt):
    """
    Generate a simple placeholder image if API fails
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a simple colored placeholder
        img = Image.new('RGB', (768, 768), color='lightblue')
        draw = ImageDraw.Draw(img)
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        
        text = f"Story Scene:\n{prompt[:50]}..."
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (768 - text_width) // 2
        y = (768 - text_height) // 2
        
        draw.text((x, y), text, fill='darkblue', font=font)
        
        # Save placeholder
        filename = f"placeholder_{abs(hash(prompt))}.png"
        img.save(filename)
        return filename
        
    except Exception as e:
        print(f"Error creating placeholder: {e}")
        return None