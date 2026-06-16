import threading
from typing import Optional
import spacy
import spacy.language

_nlp: Optional[spacy.language.Language] = None
_lock = threading.Lock()


def get_nlp() -> spacy.language.Language:
    global _nlp
    if _nlp is None:
        with _lock:
            if _nlp is None:
                _nlp = spacy.load("en_core_web_lg")
    return _nlp
