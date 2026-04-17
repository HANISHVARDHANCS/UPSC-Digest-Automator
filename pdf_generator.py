"""
pdf_generator.py  -  Fast, clean PDF generation for UPSC Digest.

Speed fixes vs original:
  - Uses multi_cell() instead of textwrap.wrap() + per-line cell() loops
  - self.output(path) instead of deprecated self.output(path, 'F')
  - No emoji anywhere (avoids cp1252 crash on Windows)
"""

from fpdf import FPDF
from datetime import datetime
import os
import re

LEFT_MARGIN   = 10
RIGHT_MARGIN  = 10
PAGE_WIDTH    = 210
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN   # 190 mm
INDENT        = 12


class PDFGenerator(FPDF):

    def __init__(self):
        super().__init__()
        self.set_margins(LEFT_MARGIN, 15, RIGHT_MARGIN)
        self.set_auto_page_break(auto=True, margin=15)

    @staticmethod
    def clean_text(text):
        if not text:
            return ""
        text = str(text)
        text = re.sub(r'[^\x00-\x7F]+', '', text)
        text = text.replace('"', "'").replace('\u201d', "'")
        text = text.replace('\u2022', '-').replace('\u2026', '...')
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    # ── Cover page ──────────────────────────────────────────────
    def add_cover(self, date_str):
        self.add_page()
        self.set_fill_color(13, 27, 62)
        self.rect(0, 0, 210, 297, 'F')

        self.set_fill_color(255, 153, 51)
        self.rect(0, 88, 210, 6, 'F')

        self.set_y(60)
        self.set_font('Helvetica', 'B', 38)
        self.set_text_color(255, 255, 255)
        self.cell(0, 18, 'UPSC DAILY', ln=True, align='C')
        self.set_font('Helvetica', 'B', 30)
        self.cell(0, 14, 'DIGEST', ln=True, align='C')

        self.set_y(105)
        self.set_font('Helvetica', 'B', 13)
        self.set_text_color(255, 153, 51)
        self.cell(0, 8, date_str.upper(), ln=True, align='C')

        self.set_y(125)
        self.set_font('Helvetica', 'I', 11)
        self.set_text_color(200, 210, 230)
        self.cell(0, 7, 'Your Daily Companion for Civil Services Examination',
                  ln=True, align='C')

        self.set_y(250)
        self.set_draw_color(255, 255, 255)
        self.set_line_width(0.4)
        self.line(50, self.get_y(), 160, self.get_y())
        self.ln(5)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(150, 160, 180)
        self.cell(0, 5, 'upscdigest.in', ln=True, align='C')

    # ── Section header ──────────────────────────────────────────
    def add_section_header(self, title):
        self.set_fill_color(13, 27, 62)
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 12)
        self.cell(CONTENT_WIDTH, 9, f'  {title}',
                  border=0, ln=True, align='L', fill=True)
        self.ln(3)

    # ── Single article ──────────────────────────────────────────
    def add_article(self, article, index):
        ct = self.clean_text

        tags_raw    = article.get('tags', ['General'])
        tags_list   = tags_raw if isinstance(tags_raw, list) else [tags_raw]
        tags_str    = ct(', '.join(tags_list))
        source_str  = ct(article.get('source', ''))
        title_str   = ct(article.get('title', ''))
        content_str = ct(article.get('content', ''))
        score       = article.get('score', 0)
        date_str    = article.get('date', '')

        if len(content_str) > 450:
            content_str = content_str[:447] + '...'

        # Index number
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(13, 27, 62)
        self.cell(INDENT, 6, f'{index}.', ln=False)

        # Tag badge
        tag_display = tags_str[:28]
        self.set_font('Helvetica', 'B', 7)
        self.set_fill_color(13, 27, 62)
        self.set_text_color(255, 255, 255)
        badge_w = self.get_string_width(f' {tag_display} ') + 3
        self.cell(badge_w, 6, f' {tag_display} ',
                  border=0, ln=False, align='C', fill=True)

        # Source + date
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 6, f'  {source_str}  |  {date_str}', ln=True)

        # Title
        self.set_x(LEFT_MARGIN + INDENT)
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(CONTENT_WIDTH - INDENT, 6, title_str,
                        border=0, align='L')

        # Content
        self.set_x(LEFT_MARGIN + INDENT)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(60, 60, 60)
        self.multi_cell(CONTENT_WIDTH - INDENT, 5, content_str,
                        border=0, align='L')

        # Key takeaway banner for high-score articles
        if score > 80:
            self.set_x(LEFT_MARGIN + INDENT)
            self.set_fill_color(255, 243, 205)
            self.set_text_color(120, 60, 0)
            self.set_font('Helvetica', 'B', 8)
            self.cell(CONTENT_WIDTH - INDENT, 6,
                      '  KEY TAKEAWAY: Important for Prelims & Mains',
                      border=0, ln=True, align='L', fill=True)

        # Separator
        self.ln(2)
        self.set_draw_color(210, 210, 210)
        self.set_line_width(0.3)
        self.line(LEFT_MARGIN + INDENT, self.get_y(),
                  PAGE_WIDTH - RIGHT_MARGIN, self.get_y())
        self.ln(4)

    # ── Table of contents ───────────────────────────────────────
    def add_toc(self, articles):
        self.add_section_header('INSIDE THIS ISSUE')
        self.set_font('Helvetica', '', 9)
        self.set_text_color(30, 30, 30)

        for i, art in enumerate(articles, 1):
            tags  = art.get('tags', ['GS'])
            tag   = self.clean_text(tags[0] if tags else 'GS')[:14]
            title = self.clean_text(art.get('title', ''))[:70]
            score = art.get('score', 0)
            star  = ' *' if score > 80 else ''

            self.set_font('Helvetica', 'B', 9)
            self.set_text_color(13, 27, 62)
            self.cell(8, 6, f'{i}.', ln=False)

            self.set_font('Helvetica', '', 8)
            self.set_fill_color(230, 237, 255)
            self.set_text_color(13, 27, 62)
            bw = self.get_string_width(f' {tag} ') + 2
            self.cell(bw, 6, f' {tag} ', border=0, ln=False, fill=True)

            self.set_font('Helvetica', '', 9)
            self.set_text_color(40, 40, 40)
            self.cell(0, 6, f'  {title}{star}', ln=True)
            self.ln(0.5)

        self.ln(3)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(130, 130, 130)
        self.cell(0, 5, '* = High priority for Prelims & Mains', ln=True)

    # ── Main generate ───────────────────────────────────────────
    def generate(self, articles, output_dir='digests'):
        if not articles:
            print('No articles to generate PDF.')
            return None

        os.makedirs(output_dir, exist_ok=True)

        today_str = datetime.now().strftime('%Y-%m-%d')
        filename  = f'UPSC_Digest_{today_str}.pdf'
        filepath  = os.path.join(output_dir, filename)

        print(f'Building PDF for {len(articles)} articles...')

        t0 = datetime.now()
        try:
            self.add_cover(datetime.now().strftime('%d %B %Y'))
            self.add_page()
            self.add_toc(articles)
            self.add_page()
            self.add_section_header('CURATED ARTICLES')

            for i, article in enumerate(articles, 1):
                self.add_article(article, i)

            # fpdf2-compatible output call
            self.output(filepath)

            elapsed = (datetime.now() - t0).total_seconds()
            size_kb = os.path.getsize(filepath) / 1024
            print(f'  Saved  : {filepath}')
            print(f'  Size   : {size_kb:.1f} KB  | Pages: {self.page_no()} | Time: {elapsed:.1f}s')
            return filepath

        except Exception as e:
            import traceback
            print(f'PDF generation failed: {e}')
            traceback.print_exc()
            return None