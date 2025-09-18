import spacy
import json
import pytextrank  # <--- ADD THIS LINE. THIS IS THE FIX.
from spacy.matcher import Matcher

# --- 1. LOAD MODELS AND DATA ---
# Load the pre-trained spaCy model
nlp = spacy.load("en_core_web_sm")

# Add the pytextrank component to the spaCy pipeline
# Now that pytextrank is imported, spaCy knows what "textrank" is.
nlp.add_pipe("textrank")

# Load the jargon dictionary from our JSON file
# Make sure the path is correct if running from the root folder
with open("data/jargon_dictionary.json", "r") as f:
    jargon_dict = json.load(f)

# --- 2. DEFINE THE MAIN PROCESSING FUNCTION ---
def demystify_document(text: str) -> dict:
    """
    Processes a legal document to extract key entities, summarize, and simplify it.
    
    Args:
        text (str): The raw text of the legal document.

    Returns:
        dict: A dictionary containing extracted entities and the simplified summary.
    """
    # Process the text with the spaCy pipeline
    doc = nlp(text)

    # --- 2A. ENTITY EXTRACTION (NER) ---
    entities = {}
    # Extract general entities recognized by the pre-trained model
    for ent in doc.ents:
        if ent.label_ in ["PERSON", "DATE", "ORG", "GPE"]: # GPE = Geo-Political Entity (cities, states)
            entities.setdefault(ent.label_, []).append(ent.text)

    # Use a rule-based Matcher for custom entities like Rent Amount
    matcher = Matcher(nlp.vocab)
    # Pattern to find amounts like "Rs. 15,000", "INR 20000", "₹500"
    rent_pattern = [
        {"TEXT": {"REGEX": "(?i)Rs\.?|INR|₹"}}, 
        {"IS_PUNCT": True, "OP": "?"},
        {"IS_DIGIT": True},
        {"IS_PUNCT": True, "OP": "?"},
        {"IS_DIGIT": True, "OP": "?"}
    ]
    matcher.add("RENT_AMOUNT", [rent_pattern])
    matches = matcher(doc)

    rent_amounts = []
    for match_id, start, end in matches:
        rent_amounts.append(doc[start:end].text)
    if rent_amounts:
        entities["RENT_AMOUNT"] = rent_amounts
    
    # Clean up duplicates
    for key in entities:
        entities[key] = list(set(entities[key]))

    # --- 2B. SUMMARIZATION ---
    # Extract the top 7 most relevant sentences using pytextrank
    try:
        summary_sentences = [sent.text.strip() for sent in doc._.textrank.summary(limit_phrases=20, limit_sentences=7)]
    except IndexError:
        # Fallback for very short texts
        summary_sentences = [sent.text.strip() for sent in doc.sents][:5]


    # --- 2C. SIMPLIFICATION ---
    simplified_summary_html = ""
    for sentence in summary_sentences:
        original_sentence = sentence
        for jargon, simple_term in jargon_dict.items():
            # Use regex to replace whole words only, case-insensitively
            import re
            sentence = re.sub(r'\b' + re.escape(jargon) + r'\b', f"<strong>{simple_term}</strong>", sentence, flags=re.IGNORECASE)
        
        # Add a paragraph break. If the sentence was simplified, show the original too.
        simplified_summary_html += f"<p>{sentence}"
        if sentence != original_sentence:
            simplified_summary_html += f"<br><small><em>(Original snippet: ...{original_sentence[:100]}...)</em></small>"
        simplified_summary_html += "</p>"


    return {
        "key_entities": entities,
        "simplified_summary_html": simplified_summary_html
    }