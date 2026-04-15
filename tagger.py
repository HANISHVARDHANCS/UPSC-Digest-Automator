class Tagger:
    KEYWORDS = {
        "Polity": ["parliament", "bill", "amendment", "constitution", "judiciary", "election", "supreme court", "lok sabha", "rajya sabha", "governor"],
        "Economy": ["gdp", "rbi", "inflation", "budget", "tax", "trade", "fiscal", "finance", "economy", "market", "crore"],
        "History": ["dynasty", "revolt", "independence", "colonial", "heritage", "ancient", "medieval", "empire"],
        "Geography": ["cyclone", "monsoon", "river", "soil", "earthquake", "coast", "Himalaya", "drought", "flood"],
        "Environment": ["climate", "species", "pollution", "carbon", "forest", "biodiversity", "wildlife", "plastic", "renewable"],
        "Science": ["isro", "mission", "vaccine", "research", "technology", "satellite", "nuclear", "space", "AI", "drone"],
        "Schemes": ["yojana", "mission", "scheme", "pradhan mantri", "launch", "niti aayog", "initiative", "program"],
        "International": ["bilateral", "treaty", "summit", "foreign", "relations", "UN", "WTO", "BRICS", "SAARC", "G20"],
        "Defense": ["army", "navy", "air force", "missile", "defense", "military", "border", "exercise"],
        "Social Justice": ["women", "child", "education", "health", "poverty", "hunger", "reservation", "minority"]
    }
    
    def tag_article(self, article):
        """Tag single article with top 2 subjects"""
        text = (article['title'] + " " + article['content']).lower()
        scores = {}
        
        for subject, keywords in self.KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scores[subject] = score
        
        if not scores:
            return "General"
        
        # Get top 2 subjects
        sorted_subjects = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        tags = [sorted_subjects[0][0]]
        if len(sorted_subjects) > 1 and sorted_subjects[1][1] >= sorted_subjects[0][1] * 0.7:
            tags.append(sorted_subjects[1][0])
        
        return tags
    
    def tag_all(self, articles):
        """Tag all articles"""
        print("🏷️ Tagging articles...")
        for article in articles:
            article['tags'] = self.tag_article(article)
        print(f"  ✓ Tagged {len(articles)} articles")
        return articles