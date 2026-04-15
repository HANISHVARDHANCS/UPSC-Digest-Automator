from fpdf import FPDF
from datetime import datetime
import os
import textwrap
import re

class PDFGenerator(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        
    def clean_text(self, text):
        """Remove all emojis and special characters"""
        if not text:
            return ""
        text = str(text)
        # Remove emojis and special Unicode characters
        text = re.sub(r'[^\x00-\x7F]+', '', text)
        # Replace common problematic characters
        text = text.replace('"', "'").replace('"', "'")
        text = text.replace('•', '-').replace('…', '...')
        return text.strip()
    
    def add_cover(self, date_str):
        """Professional cover page"""
        self.add_page()
        
        # Background color for cover
        self.set_fill_color(25, 25, 112)
        self.rect(0, 0, 210, 297, 'F')
        
        # Main title
        self.set_y(80)
        self.set_font('Helvetica', 'B', 32)
        self.set_text_color(255, 255, 255)
        self.cell(0, 20, 'UPSC DAILY', ln=True, align='C')
        self.set_font('Helvetica', 'B', 28)
        self.cell(0, 20, 'DIGEST', ln=True, align='C')
        
        # Date
        self.set_y(140)
        self.set_font('Helvetica', '', 14)
        self.set_text_color(200, 200, 200)
        self.cell(0, 10, date_str, ln=True, align='C')
        
        # Subtitle
        self.set_y(170)
        self.set_font('Helvetica', 'I', 11)
        self.cell(0, 8, 'Your Daily Companion for', ln=True, align='C')
        self.cell(0, 8, 'Civil Services Examination', ln=True, align='C')
        
        # Bottom decoration
        self.set_y(250)
        self.set_draw_color(255, 255, 255)
        self.set_line_width(0.5)
        self.line(50, self.get_y(), 160, self.get_y())
        self.ln(5)
        self.set_font('Helvetica', '', 9)
        self.cell(0, 5, 'www.upscdigest.com', ln=True, align='C')
    
    def add_section_header(self, title):
        """Add section header"""
        self.set_fill_color(240, 248, 255)
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, title, 0, 1, 'L', 1)
        self.set_draw_color(0, 51, 102)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)
    
    def add_article(self, article, index):
        """Add single article to PDF"""
        tags_str = ", ".join(article['tags']) if isinstance(article['tags'], list) else article['tags']
        tags_str = self.clean_text(tags_str)
        
        # Check if we need new page
        if self.get_y() > 250:
            self.add_page()
            self.add_section_header("CONTINUED")
        
        # Article number and tags
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(0, 102, 204)
        self.cell(12, 6, f"{index}.", 0, 0)
        
        # Tags
        self.set_font('Helvetica', 'B', 8)
        self.set_fill_color(230, 240, 255)
        self.set_text_color(0, 51, 102)
        tag_display = tags_str[:25] if len(tags_str) > 25 else tags_str
        tag_width = self.get_string_width(f" {tag_display} ") + 4
        self.cell(tag_width, 6, f" {tag_display} ", 0, 0, 'C', 1)
        
        # Source
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(100, 100, 100)
        source_text = self.clean_text(article['source'])
        self.cell(0, 6, f"  |  {source_text}", 0, 1)
        
        # Title
        self.set_x(22)
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(0, 0, 0)
        title = self.clean_text(article['title'])
        
        # Wrap title
        if self.get_string_width(title) > 160:
            title_lines = textwrap.wrap(title, width=80)
            for line in title_lines:
                self.set_x(22)
                self.cell(0, 6, line, 0, 1)
        else:
            self.cell(0, 6, title, 0, 1)
        
        # Content
        self.set_x(22)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(50, 50, 50)
        
        content = self.clean_text(article['content'])
        if len(content) > 350:
            content = content[:350] + "..."
        
        content_lines = textwrap.wrap(content, width=85)
        for line in content_lines[:4]:
            self.set_x(22)
            self.cell(0, 5, line, 0, 1)
        
        # Key takeaway for important articles
        if article.get('score', 0) > 80:
            self.set_x(22)
            self.set_fill_color(255, 248, 220)
            self.set_font('Helvetica', 'B', 8)
            self.set_text_color(139, 69, 19)
            self.cell(0, 6, "KEY TAKEAWAY: Important for Prelims & Mains", 0, 1, 'L', 1)
        
        # Separator
        self.ln(3)
        self.set_draw_color(220, 220, 220)
        self.line(22, self.get_y(), 190, self.get_y())
        self.ln(5)
    
    def generate(self, articles, output_dir="digests"):
        """Generate PDF digest"""
        if not articles:
            print("No articles to generate PDF")
            return None
        
        os.makedirs(output_dir, exist_ok=True)
        date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"UPSC_Magazine_{date_str}.pdf"
        filepath = os.path.join(output_dir, filename)
        
        print("Generating PDF magazine...")
        
        try:
            # Add cover
            self.add_cover(datetime.now().strftime("%d %B %Y"))
            
            # Table of contents
            self.add_section_header("INSIDE THIS ISSUE")
            self.set_font('Helvetica', '', 10)
            for i, article in enumerate(articles[:15], 1):
                tags_str = article['tags'][0] if article['tags'] else "GS"
                tags_str = self.clean_text(tags_str)
                self.cell(15, 6, f"{i}.", 0, 0)
                self.cell(35, 6, f"[{tags_str[:15]}]", 0, 0)
                title = self.clean_text(article['title'][:50])
                self.cell(0, 6, title, 0, 1)
                self.ln(1)
            
            # Articles
            self.add_page()
            self.add_section_header("CURATED FOR YOU")
            
            for i, article in enumerate(articles, 1):
                self.add_article(article, i)
            
            # Save
            self.output(filepath, 'F')
            
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath) / 1024
                print(f"  Saved: {filepath}")
                print(f"  Size: {file_size:.1f} KB")
                print(f"  Pages: {self.page_no()}")
                return filepath
            
        except Exception as e:
            print(f"PDF generation failed: {e}")
            import traceback
            traceback.print_exc()
        
        return None