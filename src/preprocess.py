import re

def clean_comment(text: str) -> str:
    """
    Clean YouTube comment text.
    - Remove URLs
    - Remove emojis/special chars
    - Remove extra spaces
    """
    # remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)
    
    # remove emojis & non-alphanumeric (keep .,!?)
    text = re.sub(r"[^a-zA-Z0-9\s.,!?]", "", text)
    
    # normalize spaces
    text = re.sub(r"\s+", " ", text).strip()
    
    return text
