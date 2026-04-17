"""
main.py  -  UPSC Digest pipeline entry point.

Run:
    python main.py
"""

import os
import sys
import traceback
import warnings
from datetime import datetime

# Fix Windows terminal encoding so print() never crashes
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

warnings.filterwarnings("ignore")

from scraper       import Scraper
from tagger        import Tagger
from scorer        import Scorer
from pdf_generator import PDFGenerator


def run_pipeline():
    """Run complete UPSC digest pipeline. Returns True on success."""
    print("=" * 55)
    print(f"UPSC Daily Digest Generator")
    print(f"Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    try:
        # Step 1: Scrape
        print("\nStep 1: Scraping sources...")
        scraper  = Scraper()
        articles = scraper.scrape_all()

        if not articles:
            print("WARNING: No articles scraped. Using fallback articles.")
            print("         Check your internet connection.")
            articles = get_fallback_articles()

        print(f"\n  Total articles available: {len(articles)}")

        # Step 2: Tag
        print("\nStep 2: Tagging articles...")
        tagger   = Tagger()
        articles = tagger.tag_all(articles)

        # Step 3: Score and select top 10
        print("\nStep 3: Scoring and selecting top articles...")
        scorer       = Scorer()
        top_articles = scorer.select_top_10(articles)

        if not top_articles:
            print("No articles selected after scoring.")
            return False

        # Step 4: Generate PDF
        print("\nStep 4: Generating PDF...")
        pdf_gen  = PDFGenerator()
        pdf_path = pdf_gen.generate(top_articles)

        if pdf_path and os.path.exists(pdf_path):
            print("\n" + "=" * 55)
            print(f"SUCCESS!  Digest saved to: {pdf_path}")
            print(f"Stats: {len(articles)} scraped -> {len(top_articles)} selected")
            print("\nTop 5 Articles in this Digest:")
            for i, article in enumerate(top_articles[:5], 1):
                tags_str = (", ".join(article['tags'])
                            if isinstance(article['tags'], list)
                            else str(article['tags']))
                print(f"  {i}. [{tags_str}] {article['title'][:70]}")
            print("\nOpen the PDF from the 'digests' folder.")
            print("=" * 55)
            return True
        else:
            print("PDF file was not created successfully.")
            return False

    except Exception as e:
        print(f"Pipeline failed: {str(e)}")
        traceback.print_exc()
        return False


def get_fallback_articles():
    """Emergency fallback - only used when ALL scrapers fail."""
    today = datetime.now().strftime("%Y-%m-%d")
    note  = " [FALLBACK - live scraping failed, check internet]"
    return [
        {'title': 'FALLBACK: Supreme Court Article 370 Verdict'   + note,
         'content': 'Fallback content.', 'source': 'Fallback', 'date': today},
        {'title': 'FALLBACK: RBI Repo Rate Decision'               + note,
         'content': 'Fallback content.', 'source': 'Fallback', 'date': today},
        {'title': 'FALLBACK: India GDP Growth Data'                + note,
         'content': 'Fallback content.', 'source': 'Fallback', 'date': today},
        {'title': 'FALLBACK: ISRO Mission Update'                  + note,
         'content': 'Fallback content.', 'source': 'Fallback', 'date': today},
        {'title': 'FALLBACK: Parliament Session News'              + note,
         'content': 'Fallback content.', 'source': 'Fallback', 'date': today},
    ]


if __name__ == "__main__":
    success = run_pipeline()
    if not success:
        print("\nFailed to generate digest.")
        print("Try: python test_quick.py  to test PDF generation in isolation.")