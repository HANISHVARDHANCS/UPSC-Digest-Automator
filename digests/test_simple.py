"""
Simple test to verify PDF generation works
Run this first to isolate any issues
"""

from pdf_generator import PDFGenerator
from datetime import datetime

def test_pdf_only():
    print("Testing PDF generation only...")
    
    # Simple test articles
    test_articles = [
        {
            'title': 'Test Article 1: Supreme Court Judgment',
            'content': 'The Supreme Court delivered a landmark judgment on fundamental rights. This affects millions of citizens across India.',
            'source': 'PIB',
            'tags': ['Polity'],
            'score': 95
        },
        {
            'title': 'Test Article 2: Economic Survey Released',
            'content': 'The Economic Survey projects 7% growth for next fiscal year. Inflation remains under control at 4.5%.',
            'source': 'InShorts',
            'tags': ['Economy'],
            'score': 88
        },
        {
            'title': 'Test Article 3: New Environmental Policy',
            'content': 'Government launches National Green Hydrogen Mission with INR 19,744 crore outlay. Aim to produce 5 MMT annually by 2030.',
            'source': 'PIB',
            'tags': ['Environment'],
            'score': 82
        }
    ]
    
    # Generate PDF
    pdf_gen = PDFGenerator()
    result = pdf_gen.generate(test_articles)
    
    if result:
        print(f"\n✅ SUCCESS! PDF created at: {result}")
        print("\n📁 Check the 'digests' folder in your project directory")
        print("   The PDF file should be there and open normally")
    else:
        print("\n❌ PDF creation failed")

if __name__ == "__main__":
    test_pdf_only()