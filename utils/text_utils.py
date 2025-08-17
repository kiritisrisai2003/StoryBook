import pdfplumber
import re

def extract_text_from_pdf(pdf_file):
    """Extract text from PDF with better formatting"""
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n\n"
    return text

def smart_text_splitting(text, max_chars=800):
    """Smart text splitting that preserves story flow"""
    # Clean the text
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Split by sentences first
    sentences = re.split(r'[.!?]+', text)
    
    pages = []
    current_page = ""
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        # Add proper punctuation back
        if not sentence.endswith(('.', '!', '?')):
            sentence += '.'
        
        # Check if adding this sentence exceeds the limit
        test_page = current_page + " " + sentence if current_page else sentence
        
        if len(test_page) > max_chars and current_page:
            # Save current page and start new one
            pages.append(current_page.strip())
            current_page = sentence
        else:
            current_page = test_page
    
    # Add the last page
    if current_page.strip():
        pages.append(current_page.strip())
    
    return pages

def generate_image_prompts(text_pages):
    """Generate descriptive prompts for images based on text content"""
    prompts = []
    
    for page_text in text_pages:
        # Extract key elements for visual prompt
        words = page_text.lower().split()
        
        # Look for visual elements
        visual_keywords = []
        characters = []
        settings = []
        actions = []
        
        # Simple keyword extraction (you could make this more sophisticated)
        character_words = ['boy', 'girl', 'man', 'woman', 'child', 'king', 'queen', 'prince', 'princess']
        setting_words = ['forest', 'castle', 'house', 'mountain', 'river', 'village', 'city', 'garden']
        action_words = ['running', 'flying', 'jumping', 'climbing', 'swimming', 'fighting', 'dancing']
        
        for word in words:
            if word in character_words:
                characters.append(word)
            elif word in setting_words:
                settings.append(word)
            elif word in action_words:
                actions.append(word)
        
        # Build prompt
        prompt_parts = []
        if characters:
            prompt_parts.append(f"featuring {', '.join(set(characters))}")
        if settings:
            prompt_parts.append(f"in a {', '.join(set(settings))}")
        if actions:
            prompt_parts.append(f"{', '.join(set(actions))}")
        
        if prompt_parts:
            prompt = " ".join(prompt_parts)
        else:
            # Fallback to first few words of the text
            prompt = " ".join(words[:10])
        
        prompts.append(prompt)
    
    return prompts