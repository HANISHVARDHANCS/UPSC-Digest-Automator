"""
scorer.py  -  Score and rank articles by UPSC relevance.

Key fix: today's articles get a +30 freshness bonus.
         Yesterday's articles get +10.
         Anything older gets 0 (not penalised, just not preferred).
This ensures today's news always surfaces above stale repeats.
"""

from datetime import datetime, timedelta


class Scorer:

    # High-value UPSC keywords -> +15 each
    HIGH_VALUE = [
        'supreme court', 'judgment', 'bill passed', 'parliament',
        'constitution', 'gdp', 'rbi policy', 'isro', 'defense',
        'nuclear', 'space mission', 'climate summit', 'g20',
        'lok sabha', 'rajya sabha', 'budget', 'election commission',
        'united nations', 'nato', 'world bank', 'imf', 'wto',
        'article 370', 'preamble', 'fundamental rights', 'directive principles',
        'tiger reserve', 'ramsar', 'biodiversity', 'cop',
    ]

    # Medium-value keywords -> +8 each
    MEDIUM = [
        'government', 'policy', 'scheme', 'initiative', 'launch',
        'agreement', 'treaty', 'summit', 'election', 'ministry',
        'committee', 'report', 'act', 'amendment', 'directive',
        'india', 'modi', 'cabinet', 'ordinance', 'bill', 'mission',
        'tribunal', 'commission', 'authority', 'regulation',
    ]

    # Source trust scores
    SOURCE_SCORES = {
        'PIB':              35,
        'The Hindu':        28,
        'Indian Express':   25,
        'DD News':          22,
        'Economic Times':   20,
        'Business Standard':18,
        'Hindustan Times':  18,
        'InShorts':         12,
        'Google News':      10,
    }

    def score_article(self, article):
        score = 0
        text  = (article.get('title', '') + ' ' + article.get('content', '')).lower()
        today = datetime.now().strftime('%Y-%m-%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

        for kw in self.HIGH_VALUE:
            if kw in text:
                score += 15

        for kw in self.MEDIUM:
            if kw in text:
                score += 8

        score += self.SOURCE_SCORES.get(article.get('source', ''), 8)

        # Content length bonus (max +20)
        word_count = len(article.get('content', '').split())
        score += min(word_count // 30, 20)

        # Title length bonus
        if len(article.get('title', '')) > 40:
            score += 5

        # FRESHNESS BONUS - the core fix
        art_date = article.get('date', '')
        if art_date == today:
            score += 30
        elif art_date == yesterday:
            score += 10
        # else: older -> no bonus

        article['score'] = score
        return article

    def select_top_10(self, articles):
        print('Scoring articles for UPSC relevance...')
        scored = [self.score_article(a) for a in articles]
        scored.sort(key=lambda x: x['score'], reverse=True)

        today = datetime.now().strftime('%Y-%m-%d')
        selected = []

        for article in scored:
            if len(selected) >= 12:
                break
            primary  = (article.get('tags') or ['General'])[0]
            same_tag = sum(1 for a in selected
                           if (a.get('tags') or ['General'])[0] == primary)
            # Allow max 2 per subject, but fill up to 8 regardless
            if same_tag < 2 or len(selected) < 8:
                selected.append(article)

        top_10 = selected[:10]

        if top_10:
            avg   = sum(a['score'] for a in top_10) // len(top_10)
            fresh = sum(1 for a in top_10 if a.get('date') == today)
            print(f'  Selected {len(top_10)} articles | avg score: {avg} | from today: {fresh}/{len(top_10)}')
        else:
            print('  No articles selected.')

        return top_10