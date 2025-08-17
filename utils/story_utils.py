import re

def extract_visual_elements(scene_text):
    """
    Extract key visual elements from a scene for image generation
    """
    # Convert to lowercase for analysis
    text = scene_text.lower()
    
    # Character detection
    characters = []
    character_words = ['boy', 'girl', 'child', 'hero', 'prince', 'princess', 'man', 'woman', 
                      'king', 'queen', 'knight', 'wizard', 'dragon', 'animal', 'lion', 'bear']
    
    # Setting detection
    settings = []
    setting_words = ['forest', 'castle', 'mountain', 'river', 'village', 'cave', 'bridge', 
                    'house', 'garden', 'field', 'valley', 'tree', 'hill', 'path']
    
    # Action detection
    actions = []
    action_words = ['running', 'walking', 'flying', 'climbing', 'fighting', 'jumping', 
                   'swimming', 'dancing', 'riding', 'exploring', 'discovering']
    
    # Extract elements
    words = text.split()
    for word in words:
        clean_word = re.sub(r'[^\w]', '', word)
        if clean_word in character_words:
            characters.append(clean_word)
        elif clean_word in setting_words:
            settings.append(clean_word)
        elif clean_word in action_words:
            actions.append(clean_word)
    
    # Build descriptive prompt
    prompt_parts = []
    
    if characters:
        unique_chars = list(set(characters))[:2]  # Limit to 2 main characters
        prompt_parts.append(f"{' and '.join(unique_chars)}")
    
    if actions:
        main_action = actions[0]  # Take the first action found
        prompt_parts.append(f"{main_action}")
    
    if settings:
        main_setting = settings[0]  # Take the first setting
        prompt_parts.append(f"in a {main_setting}")
    
    if not prompt_parts:
        # Fallback: use first few words of the scene
        words = scene_text.split()[:8]
        prompt_parts = [' '.join(words)]
    
    return ' '.join(prompt_parts)