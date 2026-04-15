from datetime import datetime

class Scorer:
    def score_article(self, article):
        """Score article based on UPSC relevance"""
        score = 0
        text = (article['title'] + " " + article['content']).lower()
        
        # High-value keywords (more weightage)
        high_value_keywords = ["supreme court", "judgment", "bill passed", "parliament", 
                               "constitution", "gdp", "rbi policy", "isro", "defense",
                               "nuclear", "space mission", "climate summit", "g20"]
        
        for keyword in high_value_keywords:
            if keyword in text:
                score += 15
        
        # Medium-value keywords
        medium_keywords = ["government", "policy", "scheme", "initiative", "launch",
                          "agreement", "treaty", "summit", "election", "budget"]
        
        for keyword in medium_keywords:
            if keyword in text:
                score += 8
        
        # Source importance
        source_scores = {
            'PIB': 30,           # Government releases - most important
            'The Hindu': 25,     # Most trusted for UPSC
            'Indian Express': 22,
            'DD News': 20,
            'Static GK': 18,
            'Current Affairs': 15
        }
        
        score += source_scores.get(article['source'], 10)
        
        # Length bonus (more detailed content)
        word_count = len(article['content'].split())
        score += min(word_count // 50, 20)  # Up to 20 points for length
        
        # Title clarity bonus
        if len(article['title']) > 40:
            score += 5
        
        # Date relevance
        if article.get('date') == datetime.now().strftime("%Y-%m-%d"):
            score += 10
        
        article['score'] = score
        return article
    
    def select_top_10(self, articles):
        """Score and select top 10 most relevant articles"""
        print("📊 Scoring articles for UPSC relevance...")
        scored = [self.score_article(a) for a in articles]
        scored.sort(key=lambda x: x['score'], reverse=True)
        
        # Ensure diversity of subjects
        selected = []
        subjects_selected = set()
        
        for article in scored:
            if len(selected) >= 12:  # Take 12, will trim to 10
                break
            
            # Get primary subject
            primary_subject = article['tags'][0] if article['tags'] else "General"
            
            # Allow up to 2 articles per subject
            subject_count = sum(1 for a in selected if a['tags'][0] == primary_subject)
            
            if subject_count < 2 or len(selected) < 8:  # More flexible for top picks
                selected.append(article)
                subjects_selected.add(primary_subject)
        
        # Take top 10
        top_10 = selected[:10]
        
        print(f"  ✓ Selected {len(top_10)} high-quality articles")
        print(f"  📊 Average score: {sum(a['score'] for a in top_10) // len(top_10)}")
        
        return top_10