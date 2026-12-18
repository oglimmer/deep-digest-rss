# Single source of truth for article tags and their tag-group categories.
CATEGORY_TAGS = {
    "Technology": ["Softwareentwicklung", "Algorithmen", "Datenanalyse", "IT-Sicherheit",
                   "Künstliche Intelligenz", "Elektromobilität", "Technologie", "Innovation", "Cyberkriminalität"],
    "Environment": ["Klimaschutz", "Umwelt", "Nachhaltigkeit", "Energie"],
    "Politics": ["Politik", "Gesellschaft", "Demokratie", "Migration", "Konflikte", "Recht", "Sicherheit"],
    "Economy": ["Wirtschaft", "Verkehr", "Handel", "Infrastruktur"],
    "Science": ["Astronomie", "Forschung", "Weltraum", "Wissenschaft"],
    "Culture": ["Kunst", "Kultur", "Medien", "Bildung", "Geschichte", "Literatur", "Film", "Musik"],
    "Health": ["Gesundheit"],
    "Sports": ["Fußball", "Sport"],
}

VALID_TAGS = [t for tags in CATEGORY_TAGS.values() for t in tags]
