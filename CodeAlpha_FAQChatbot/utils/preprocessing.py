import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import wordpunct_tokenize


# Download required NLTK resources
try:
    stopwords.words("english")
except LookupError:
    nltk.download("stopwords")


def preprocess_text(text):
    """
    Clean and preprocess user input text.

    Steps:
    1. Convert text to lowercase.
    2. Remove special characters and numbers.
    3. Tokenize text.
    4. Remove English stopwords.
    """

    # Handle invalid input
    if not isinstance(text, str) or not text.strip():
        return []

    # Convert text to lowercase
    text = text.lower()

    # Remove punctuation and numbers
    text = re.sub(r'[^a-z\s]', ' ', text)

    # Tokenize the text
    tokens = wordpunct_tokenize(text)

    # Load English stopwords
    stop_words = set(stopwords.words("english"))

    # Remove stopwords
    cleaned_tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    return cleaned_tokens