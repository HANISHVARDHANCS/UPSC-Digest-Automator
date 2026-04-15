from pdf_generator import PDFGenerator
from datetime import datetime

# Sample articles
test_articles = [
    {'title': 'Test Article 1', 'content': 'This is a test content for UPSC preparation.', 
     'source': 'Test', 'tags': ['Polity'], 'score': 85},
    {'title': 'Test Article 2', 'content': 'Another important news for civil services exam.',
     'source': 'Test', 'tags': ['Economy'], 'score': 72}
]

# Generate PDF
pdf_gen = PDFGenerator()
pdf_gen.generate(test_articles)
print("✅ Test PDF created in 'digests' folder!")