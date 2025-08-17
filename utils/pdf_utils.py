from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.units import inch
from reportlab.lib.colors import Color, black, darkblue
from reportlab.pdfbase import pdfutils
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import io
import textwrap
import os

class StoryBookCanvas:
    def __init__(self, buffer, pagesize=A4):
        self.buffer = buffer
        self.pagesize = pagesize
        self.width, self.height = pagesize
        self.canvas = canvas.Canvas(buffer, pagesize=pagesize)
        
    def add_title_page(self, title="My Storybook"):
        """Create an attractive title page"""
        c = self.canvas
        
        # Background color
        c.setFillColor(Color(0.9, 0.95, 1.0))  # Light blue
        c.rect(0, 0, self.width, self.height, fill=1)
        
        # Title
        c.setFillColor(darkblue)
        c.setFont("Helvetica-Bold", 36)
        title_width = c.stringWidth(title, "Helvetica-Bold", 36)
        c.drawString((self.width - title_width) / 2, self.height - 150, title)
        
        # Decorative elements
        c.setStrokeColor(darkblue)
        c.setLineWidth(3)
        c.line(100, self.height - 200, self.width - 100, self.height - 200)
        c.line(100, self.height - 210, self.width - 100, self.height - 210)
        
        # Add a simple illustration placeholder
        c.setFillColor(Color(1, 0.9, 0.8))  # Light peach
        c.circle(self.width / 2, self.height / 2, 80, fill=1)
        
        c.setFillColor(black)
        c.setFont("Helvetica", 16)
        subtitle = "An AI Generated Story"
        subtitle_width = c.stringWidth(subtitle, "Helvetica", 16)
        c.drawString((self.width - subtitle_width) / 2, 100, subtitle)
        
        c.showPage()
    
    def add_text_page(self, text, page_num, font_size=16):
        """Create a beautifully formatted text page"""
        c = self.canvas
        
        # Background
        c.setFillColor(Color(1, 1, 0.95))  # Cream background
        c.rect(0, 0, self.width, self.height, fill=1)
        
        # Page border
        c.setStrokeColor(Color(0.7, 0.7, 0.7))
        c.setLineWidth(2)
        c.rect(40, 40, self.width - 80, self.height - 80, fill=0)
        
        # Inner decorative border
        c.setStrokeColor(Color(0.9, 0.9, 0.9))
        c.setLineWidth(1)
        c.rect(60, 60, self.width - 120, self.height - 120, fill=0)
        
        # Text area
        margin = 80
        text_width = self.width - 2 * margin
        
        # Wrap text properly
        c.setFillColor(black)
        c.setFont("Helvetica", font_size)
        
        # Split text into paragraphs and wrap each paragraph
        paragraphs = text.split('\n\n')
        y_position = self.height - 120
        line_height = font_size + 8
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                continue
                
            # Wrap paragraph text
            wrapped_lines = textwrap.wrap(paragraph, width=int(text_width / (font_size * 0.6)))
            
            for line in wrapped_lines:
                if y_position < 120:  # If we're too close to bottom, break
                    break
                c.drawString(margin, y_position, line)
                y_position -= line_height
            
            y_position -= line_height * 0.5  # Extra space between paragraphs
        
        # Page number
        c.setFont("Helvetica", 12)
        page_text = f"Page {page_num}"
        page_width = c.stringWidth(page_text, "Helvetica", 12)
        c.drawString((self.width - page_width) / 2, 60, page_text)
        
        c.showPage()
    
    def add_image_page(self, image_path, page_num):
        """Create an image page with proper formatting"""
        c = self.canvas
        
        if not image_path or not os.path.exists(image_path):
            # Create placeholder page
            c.setFillColor(Color(0.95, 0.95, 1))  # Very light blue
            c.rect(0, 0, self.width, self.height, fill=1)
            
            c.setFillColor(Color(0.8, 0.8, 0.8))
            c.setFont("Helvetica", 24)
            placeholder_text = "Illustration"
            text_width = c.stringWidth(placeholder_text, "Helvetica", 24)
            c.drawString((self.width - text_width) / 2, self.height / 2, placeholder_text)
        else:
            try:
                # White background
                c.setFillColor(Color(1, 1, 1))
                c.rect(0, 0, self.width, self.height, fill=1)
                
                # Image border/frame
                frame_margin = 60
                frame_width = self.width - 2 * frame_margin
                frame_height = self.height - 140  # Leave space for page number
                
                # Decorative frame
                c.setStrokeColor(Color(0.6, 0.6, 0.6))
                c.setLineWidth(3)
                c.rect(frame_margin - 10, 80, frame_width + 20, frame_height, fill=0)
                
                # Load and draw image
                img = ImageReader(image_path)
                c.drawImage(img, frame_margin, 90, width=frame_width, height=frame_height - 20, 
                          preserveAspectRatio=True, mask='auto')
                
            except Exception as e:
                print(f"Error loading image {image_path}: {e}")
                # Fallback to placeholder
                c.setFillColor(Color(0.9, 0.9, 0.9))
                c.rect(60, 90, self.width - 120, self.height - 180, fill=1)
        
        # Page number
        c.setFont("Helvetica", 12)
        page_text = f"Page {page_num}"
        page_width = c.stringWidth(page_text, "Helvetica", 12)
        c.drawString((self.width - page_width) / 2, 60, page_text)
        
        c.showPage()
    
    def save(self):
        self.canvas.save()
        self.buffer.seek(0)
        return self.buffer

def create_enhanced_storybook_pdf(title, text_pages, visuals, font_size=16):
    """Create an enhanced storybook PDF with proper formatting"""
    buffer = io.BytesIO()
    storybook = StoryBookCanvas(buffer)
    
    # Add title page
    storybook.add_title_page(title)
    
    page_num = 1
    
    # Create alternating text and image pages
    for idx, text in enumerate(text_pages):
        # Add text page
        storybook.add_text_page(text, page_num, font_size)
        page_num += 1
        
        # Add corresponding image page
        image_path = visuals[idx] if idx < len(visuals) else None
        storybook.add_image_page(image_path, page_num)
        page_num += 1
    
    return storybook.save()