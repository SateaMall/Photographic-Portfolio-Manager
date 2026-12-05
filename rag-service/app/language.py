import re

# The small chat model does not notice the question's language by itself, so the code
# detects it and names it. Only French and English are expected on this site.
FRENCH_WORDS = {
    "quel", "quelle", "quels", "quelles", "qui", "que", "qu", "quoi", "chez", "comment", "pourquoi", "combien",
    "est", "sont", "le", "la", "les", "de", "des", "du", "un", "une", "et", "ou", "je", "tu", "il",
    "elle", "mon", "ma", "mes", "ce", "cette", "ces", "pour", "avec", "dans", "sur", "peut", "faire",
    "fait", "faits", "projets", "parcours", "compétences", "loisirs",
}
FRENCH_LETTERS = set("àâçéèêëîïôûùüœ")


def is_french(question: str) -> bool:
    text = question.lower()
    if any(letter in FRENCH_LETTERS for letter in text):
        return True
    words = re.findall(r"[a-zàâçéèêëîïôûùüœ]+", text)
    return sum(word in FRENCH_WORDS for word in words) >= 2


def language_rule(question: str) -> str:
    """The last line the model reads: small models follow the final instruction best."""
    if is_french(question):
        return "Réponds uniquement en français."
    return "Answer in English."
