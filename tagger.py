class Tagger:
    KEYWORDS = {
        "Polity":         ["parliament", "bill", "amendment", "constitution", "judiciary", "election",
                           "supreme court", "lok sabha", "rajya sabha", "governor", "tribunal",
                           "ordinance", "cabinet", "minister", "president", "vice president"],
        "Economy":        ["gdp", "rbi", "inflation", "budget", "tax", "trade", "fiscal", "finance",
                           "economy", "market", "crore", "rupee", "monetary", "repo rate", "msme",
                           "fdi", "exports", "imports", "gst", "sebi"],
        "History":        ["dynasty", "revolt", "independence", "colonial", "heritage", "ancient",
                           "medieval", "empire", "mughal", "british", "freedom struggle"],
        "Geography":      ["cyclone", "monsoon", "river", "soil", "earthquake", "coast", "himalaya",
                           "drought", "flood", "glacier", "tectonic", "peninsula", "delta"],
        "Environment":    ["climate", "species", "pollution", "carbon", "forest", "biodiversity",
                           "wildlife", "plastic", "renewable", "tiger", "elephant", "coral", "wetland",
                           "ramsar", "cop", "paris agreement", "net zero", "emissions"],
        "Science":        ["isro", "mission", "vaccine", "research", "technology", "satellite",
                           "nuclear", "space", "ai", "drone", "chandrayaan", "gaganyaan",
                           "semiconductor", "quantum", "biotech"],
        "Schemes":        ["yojana", "mission", "scheme", "pradhan mantri", "launch", "niti aayog",
                           "initiative", "program", "portal", "app", "digital india"],
        "International":  ["bilateral", "treaty", "summit", "foreign", "relations", "un", "wto",
                           "brics", "saarc", "g20", "quad", "asean", "imf", "world bank",
                           "united nations", "security council", "nato", "g7"],
        "Defense":        ["army", "navy", "air force", "missile", "defense", "military", "border",
                           "exercise", "agnipath", "drdo", "lac", "loc", "insurgency"],
        "Social Justice": ["women", "child", "education", "health", "poverty", "hunger",
                           "reservation", "minority", "dalit", "tribal", "obc", "disability",
                           "maternal", "infant mortality"],
    }

    def tag_article(self, article):
        text   = (article['title'] + " " + article['content']).lower()
        scores = {}

        for subject, keywords in self.KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[subject] = score

        if not scores:
            return ["General"]

        sorted_subjects = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        tags = [sorted_subjects[0][0]]
        if (len(sorted_subjects) > 1
                and sorted_subjects[1][1] >= sorted_subjects[0][1] * 0.7):
            tags.append(sorted_subjects[1][0])

        return tags

    def tag_all(self, articles):
        print("Tagging articles...")
        for article in articles:
            article['tags'] = self.tag_article(article)
        print(f"  Tagged {len(articles)} articles")
        return articles