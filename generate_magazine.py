"""
Generate UPSC Magazine with rich content
"""

from pdf_generator import PDFGenerator
from datetime import datetime

# High-quality UPSC content (no emojis)
upsc_articles = [
    {
        'title': "Supreme Court Verdict on Electoral Bonds: A Landmark Judgment for Transparency",
        'content': "In a historic 5-0 judgment, the Supreme Court struck down the electoral bonds scheme, terming it 'unconstitutional' and a violation of citizens' right to information. Key highlights: The court held that anonymous political funding infringes upon the fundamental right of voters to know about political funding sources. SBI has been directed to disclose all donations received through electoral bonds to the Election Commission. The scheme was introduced in 2018 as an alternative to cash donations but was criticized for lack of transparency. This judgment reinforces the principle of transparency in electoral processes and strengthens democratic accountability. Political parties will now have to disclose donor identities. This judgment is crucial for UPSC GS Paper II (Polity and Governance) covering electoral reforms, right to information (Article 19), and the role of judiciary in protecting democratic values.",
        'source': 'Supreme Court Observer',
        'tags': ['Polity and Governance'],
        'score': 95
    },
    {
        'title': "RBI Monetary Policy Report: Growth Projections and Inflation Dynamics",
        'content': "The Reserve Bank of India's Monetary Policy Committee released its first bi-monthly policy for FY25 with key decisions: Repo rate maintained at 6.5% for the sixth consecutive time. GDP growth forecast revised upwards to 7.2% for FY25 from earlier 7%, driven by robust manufacturing PMI and services sector growth. CPI inflation projected at 4.5% for FY25. Key Policy Stance: Withdrawal of accommodation continues, indicating that rate cuts are not imminent. Other Announcements: UPI transaction limit for healthcare and education increased to 5 lakh rupees. New guidelines for digital lending apps to protect consumers. This policy review is essential for UPSC GS Paper III (Economy) covering monetary policy tools, inflation targeting framework, and financial inclusion initiatives.",
        'source': 'RBI Bulletin',
        'tags': ['Economy and Development'],
        'score': 92
    },
    {
        'title': "Chandrayaan-3 Mission: Scientific Discoveries and Future Implications",
        'content': "ISRO's Chandrayaan-3 mission continues to yield significant scientific discoveries. First-ever temperature profile of lunar south pole shows extreme variations. In-situ measurements confirmed the presence of Sulphur in lunar soil, along with Aluminum, Calcium, Iron, Chromium, Titanium, Manganese, Silicon, and Oxygen. The Radio Anatomy of Moon Bound Hypersensitive ionosphere and Atmosphere payload recorded sparse plasma density. Future missions announced include Chandrayaan-4 sample return mission for 2026-27, LUPEX joint mission with Japan for polar exploration in 2026, and Gaganyaan first human spaceflight in 2025. This mission establishes India as a space power and is crucial for UPSC GS Paper III (Science and Technology).",
        'source': 'ISRO',
        'tags': ['Science and Technology'],
        'score': 94
    },
    {
        'title': "G20 Summit 2023: Outcomes and India's Diplomatic Achievements",
        'content': "India successfully hosted the G20 Summit achieving several diplomatic breakthroughs. The African Union joined G20 as permanent member (55 countries), transforming it into G21. The New Delhi Declaration achieved consensus on all 83 paragraphs. Climate Action Commitments include tripling global renewable energy capacity by 2030, 5.9 trillion dollar climate finance target, and Loss and Damage Fund operationalization. A Debt Relief Framework was agreed for distressed economies. Cryptocurrency Regulation framework approved by 2025. The India-Middle East-Europe Corridor was launched with the US, EU, Saudi Arabia, UAE, Jordan, and Israel. A Global Biofuels Alliance was formed with 19 countries. This diplomatic success is vital for UPSC GS Paper II (International Relations).",
        'source': 'MEA Briefing',
        'tags': ['International Relations'],
        'score': 96
    },
    {
        'title': "Women's Reservation Bill: Implementation Challenges and Timeline",
        'content': "The Parliament passed the Constitution 128th Amendment Bill providing 33% reservation for women in Lok Sabha and state assemblies. Key provisions include reservation of one-third seats for women, which also applies to seats reserved for SC/STs, and rotation of reserved constituencies after each delimitation. Implementation awaits completion of delimitation exercise post-2026 census, likely effective from 2029 general elections. Critical issues include the delay factor making women wait 5-7 more years, rotation concerns affecting continuity, and no separate reservation for OBC women. This legislation is crucial for UPSC GS Paper I (Social Justice) and GS Paper II (Polity).",
        'source': 'PRS India',
        'tags': ['Polity and Governance', 'Social Justice'],
        'score': 93
    },
    {
        'title': "India's Green Hydrogen Mission: Transforming Energy Landscape",
        'content': "The National Green Hydrogen Mission launched with 19,744 crore rupee outlay aims to make India a global hub for green hydrogen production. Targets include 5 million metric tonnes per annum by 2030, 125 GW of new renewable capacity, 8 lakh crore rupee total investment potential, and 50 MMT CO2 equivalent annual emission reduction. Key components include the SIGHT Program with incentive of 50 rupees per kg for green hydrogen production, Production-Linked Incentive for electrolyzer manufacturing, and Viability Gap Funding for pilot projects. Green Hydrogen Hubs are planned in Visakhapatnam and Kandla with 5 regional hubs. This mission is critical for UPSC GS Paper III (Environment and Economy).",
        'source': 'MNRE Report',
        'tags': ['Environment', 'Economy and Development'],
        'score': 91
    },
    {
        'title': "New Criminal Laws: Bharatiya Nyaya Sanhita Explained",
        'content': "The government has introduced three new criminal laws to replace colonial-era codes, effective July 1, 2024. Bharatiya Nyaya Sanhita replaces IPC 1860, Bharatiya Nagarik Suraksha Sanhita replaces CrPC 1898, and Bharatiya Sakshya Adhiniyam replaces Evidence Act 1872. Major changes include new offenses for mob lynching (life imprisonment or death penalty), terrorism, and organized crime including cybercrime. Sedition was removed and replaced with 'acts endangering sovereignty'. Community service was introduced as a penalty for the first time. Time limits were introduced for judgments within 30 days and charges framed within 60 days. Electronic evidence including WhatsApp and emails is now admissible. These reforms are crucial for UPSC GS Paper II (Polity and Governance).",
        'source': 'Law Commission',
        'tags': ['Polity and Governance'],
        'score': 90
    },
    {
        'title': "Climate Change Performance Index 2024: India's Rankings Analysis",
        'content': "The Climate Change Performance Index 2024 shows significant progress for India ranking 7th overall. Category-wise performance: GHG Emissions rank 5th with per capita emissions 2.4 tCO2e vs global average 6.3, carbon intensity reduced by 25% from 2015 levels. Renewable Energy rank 12th with share in primary energy at 28%, solar capacity growth at 63 GW installed. Energy Use rank 4th with per capita energy consumption 25 GJ far below global average of 75 GJ. Climate Policy rank 6th with NDC targets upgraded. India is the only G20 country on track for 2 degree Paris commitment and achieved NDC targets for emission intensity 8 years early. This analysis is important for UPSC GS Paper III (Environment).",
        'source': 'CCPI Report',
        'tags': ['Environment', 'International Relations'],
        'score': 89
    }
]

# Generate magazine
print("=" * 50)
print("Generating UPSC Magazine with Rich Content")
print("=" * 50)

pdf_gen = PDFGenerator()
result = pdf_gen.generate(upsc_articles)

if result:
    print("\n" + "=" * 50)
    print("SUCCESS! PROFESSIONAL MAGAZINE CREATED!")
    print("=" * 50)
    print(f"Location: {result}")
    print(f"Articles: {len(upsc_articles)} high-quality pieces")
    print("Subjects covered: Polity, Economy, Environment, IR, Science and Tech")
    print("\nOpen the PDF - it's formatted like a real magazine!")
    print("  - Professional cover page")
    print("  - Space-efficient layout")
    print("  - Key takeaways highlighted")
else:
    print("Failed to generate magazine")