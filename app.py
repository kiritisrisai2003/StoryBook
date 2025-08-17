import streamlit as st
from backend.story_generator import generate_story_from_idea
from backend.image_generator import generate_image_huggingface, generate_placeholder_image
from utils.text_utils import extract_text_from_pdf
from utils.pdf_utils import create_enhanced_storybook_pdf
from utils.story_utils import extract_visual_elements
import os
import time

# Page configuration
st.set_page_config(
    page_title="🏰 AI Storybook Creator", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-title {
    font-size: 3.5rem;
    background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    font-weight: bold;
    margin-bottom: 1rem;
}
.story-idea-box {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 15px;
    color: white;
    margin: 1rem 0;
}
.scene-preview {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 10px;
    border-left: 4px solid #4ECDC4;
    margin: 0.5rem 0;
}
.stats-container {
    background: linear-gradient(45deg, #FFA07A, #FFE4B5);
    padding: 1rem;
    border-radius: 10px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-title">🏰 AI Storybook Creator</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Transform your story ideas into magical illustrated books!</p>', unsafe_allow_html=True)

# Sidebar Settings
with st.sidebar:
    st.header("⚙️ Storybook Settings")
    
    # Book settings
    story_title = st.text_input("📚 Book Title", value="My Adventure Story")
    target_pages = st.slider("📄 Number of Scenes", 4, 10, 6)
    font_size = st.slider("🔤 Font Size", 12, 24, 16)
    
    # Image settings  
    st.header("🎨 Illustration Settings")
    generate_images = st.checkbox("🖼️ Generate Illustrations", value=True)
    
    if generate_images:
        image_style = st.selectbox("🎭 Art Style", [
            "children's book illustration",
            "fantasy art",
            "watercolor painting",
            "cartoon style",
            "storybook art"
        ])
    
    # API Keys Status
    st.header("🔑 API Status")
    groq_key = os.getenv("GROQ_API_KEY")
    hf_key = os.getenv("HUGGINGFACE_API_KEY")
    
    if groq_key:
        st.success("✅ Groq API Connected")
    else:
        st.error("❌ Groq API Key Missing")
    
    if generate_images:
        if hf_key:
            st.success("✅ Hugging Face API Connected")
        else:
            st.warning("⚠️ HuggingFace API Key Missing - Will use placeholders")

# Main Content Area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💡 What's Your Story Idea?")
    
    # Story idea input
    story_idea = st.text_area(
        "✍️ Describe your story idea (AI will create the full story):",
        height=150,
        placeholder="Example: A brave young girl discovers a magical forest where animals can talk and must help them save their home from an evil wizard..."
    )
    
    # Example ideas
    with st.expander("💭 Need inspiration? Try these ideas:"):
        example_ideas = [
            "A boy who can talk to dragons goes on a quest to find a lost treasure",
            "A girl finds a magic paintbrush that brings her drawings to life",
            "Twin siblings discover a portal to a world made entirely of candy",
            "A young knight must rescue a village from a friendly but clumsy giant",
            "A child who is afraid of the dark learns that shadows can be helpful friends"
        ]
        
        for i, idea in enumerate(example_ideas):
            if st.button(f"💫 {idea}", key=f"example_{i}"):
                story_idea = idea
                st.rerun()

with col2:
    if story_idea:
        st.markdown('<div class="story-idea-box">', unsafe_allow_html=True)
        st.write("📖 **Your Story Idea:**")
        st.write(story_idea)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Estimated output
        st.info(f"📊 Will generate ~{target_pages} scenes with {'illustrations' if generate_images else 'text only'}")

# Generation Section
if story_idea:
    if st.button("🚀 Create My Storybook!", type="primary", use_container_width=True):
        
        # Progress tracking
        progress_container = st.container()
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Step 1: Generate story from idea
                status_text.success("🤖 AI is writing your story...")
                progress_bar.progress(10)
                
                story_scenes = generate_story_from_idea(story_idea, target_pages)
                
                if not story_scenes:
                    st.error("❌ Failed to generate story. Please try again.")
                    st.stop()
                
                progress_bar.progress(30)
                status_text.success(f"✅ Generated {len(story_scenes)} story scenes!")
                
                # Step 2: Generate images
                images = []
                
                if generate_images:
                    status_text.info("🎨 Creating illustrations...")
                    
                    for i, scene in enumerate(story_scenes):
                        # Extract visual prompt from scene
                        visual_prompt = extract_visual_elements(scene)
                        
                        status_text.info(f"🎨 Drawing scene {i+1}/{len(story_scenes)}: {visual_prompt[:50]}...")
                        
                        # Try Hugging Face API first
                        image_path = generate_image_huggingface(visual_prompt, image_style)
                        
                        # Fallback to placeholder if API fails
                        if not image_path:
                            image_path = generate_placeholder_image(visual_prompt)
                        
                        images.append(image_path)
                        
                        # Update progress
                        progress = 30 + (50 * (i + 1) / len(story_scenes))
                        progress_bar.progress(int(progress))
                        
                        # Small delay to prevent API rate limiting
                        time.sleep(1)
                else:
                    images = [None] * len(story_scenes)
                    progress_bar.progress(80)
                
                # Step 3: Create PDF
                status_text.info("📚 Assembling your storybook...")
                progress_bar.progress(90)
                
                pdf_buffer = create_enhanced_storybook_pdf(story_title, story_scenes, images, font_size)
                progress_bar.progress(100)
                
                status_text.success("✨ Your storybook is ready!")
                
                # Success message and download
                st.balloons()
                st.success("🎉 **Your magical storybook has been created!**")
                
                # Download button
                st.download_button(
                    label="📥 Download Your Storybook PDF",
                    data=pdf_buffer,
                    file_name=f"{story_title.replace(' ', '_')}_storybook.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                
                # Preview Section
                st.header("📖 Storybook Preview")
                
                # Story statistics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown('<div class="stats-container">', unsafe_allow_html=True)
                    st.metric("📄 Total Pages", len(story_scenes) * 2 + 1)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col2:
                    st.markdown('<div class="stats-container">', unsafe_allow_html=True)
                    st.metric("📝 Story Scenes", len(story_scenes))
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col3:
                    st.markdown('<div class="stats-container">', unsafe_allow_html=True)
                    working_images = len([img for img in images if img and os.path.exists(img)])
                    st.metric("🖼️ Illustrations", working_images)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col4:
                    st.markdown('<div class="stats-container">', unsafe_allow_html=True)
                    total_words = sum(len(scene.split()) for scene in story_scenes)
                    st.metric("📊 Total Words", total_words)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                # Scene previews
                st.subheader("📚 Story Scenes Preview")
                
                for i, scene in enumerate(story_scenes):
                    with st.expander(f"Scene {i+1}"):
                        col_text, col_img = st.columns([3, 2])
                        
                        with col_text:
                            st.markdown(f'<div class="scene-preview">{scene}</div>', unsafe_allow_html=True)
                        
                        with col_img:
                            if generate_images and i < len(images) and images[i] and os.path.exists(images[i]):
                                st.image(images[i], caption=f"Scene {i+1} Illustration", use_column_width=True)
                            else:
                                st.info("🖼️ Illustration placeholder")
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
                st.info("💡 Please check your API keys and try again.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 2rem;">
    <h3>🔧 Setup Instructions</h3>
    <p>To use this app, you need to set up API keys in your <code>.env</code> file:</p>
    <ul style="list-style: none;">
        <li>📝 <strong>GROQ_API_KEY</strong> - For story generation (get from groq.com)</li>
        <li>🎨 <strong>HUGGINGFACE_API_KEY</strong> - For image generation (get from huggingface.co)</li>
    </ul>
    <p><em>✨ Transform simple ideas into magical illustrated storybooks! ✨</em></p>
</div>
""", unsafe_allow_html=True)