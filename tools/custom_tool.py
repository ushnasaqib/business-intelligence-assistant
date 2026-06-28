"""
tools/custom_tool.py
====================
Custom Python summarization tool — no external API required.
Extracts key sentences using frequency-based scoring.
Used by: Analysis Agent
"""

import re
from collections import Counter
from crewai.tools import tool


@tool("Text Summarizer Tool")
def summarize_tool(text: str, max_sentences: int = 5) -> str:
    """
    Summarize a long text by extracting the most important sentences
    using a frequency-based scoring algorithm (custom Python tool).

    Args:
        text         : The input text to summarize.
        max_sentences: Maximum number of sentences to include (default 5).

    Returns:
        A concise summary string.
    """
    if not text or not text.strip():
        return "No text provided for summarization."

    try:
        return _extractive_summarize(text, max_sentences)
    except Exception as e:
        # Fallback: return first N sentences if algorithm fails
        sentences = _split_sentences(text)
        fallback = " ".join(sentences[:max_sentences])
        return f"[Summarizer fallback] {fallback}" if fallback else f"Summarization failed: {e}"


def _split_sentences(text: str) -> list:
    """Split text into sentences."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 20]


def _extractive_summarize(text: str, max_sentences: int) -> str:
    """
    Frequency-based extractive summarization.
    Steps:
      1. Tokenize words (lowercase, remove stopwords).
      2. Score each sentence by sum of word frequencies.
      3. Return top-N highest-scoring sentences in original order.
    """
    STOPWORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "has", "have", "had", "it", "its", "this", "that", "these", "those",
        "i", "we", "you", "he", "she", "they", "not", "as", "so", "if", "do",
        "does", "did", "will", "would", "could", "should", "may", "might",
        "also", "than", "then", "into", "about", "which", "who", "what",
    }

    sentences = _split_sentences(text)
    if not sentences:
        return "Could not extract sentences from the provided text."

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    # Word frequency
    words = re.findall(r'\b[a-z]{3,}\b', text.lower())
    word_freq = Counter(w for w in words if w not in STOPWORDS)

    if not word_freq:
        return " ".join(sentences[:max_sentences])

    # Score sentences
    scores = {}
    for i, sent in enumerate(sentences):
        sent_words = re.findall(r'\b[a-z]{3,}\b', sent.lower())
        score = sum(word_freq.get(w, 0) for w in sent_words if w not in STOPWORDS)
        # Normalise by sentence length to avoid bias toward long sentences
        scores[i] = score / max(len(sent_words), 1)

    # Top-N sentence indices, sorted back into document order
    top_indices = sorted(
        sorted(scores, key=scores.get, reverse=True)[:max_sentences]
    )

    summary = " ".join(sentences[i] for i in top_indices)
    return summary
