import itertools
import json
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from math import exp, sqrt
from pathlib import Path

ARTIFACT = Path(__file__).parents[1] / "models/week14/model.json"


def normalize(text):
    text = unicodedata.normalize("NFC", text).casefold()
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    return " ".join(text.split())


def tokens(text):
    return re.findall(r"\w+(?:[./+-]\w+|\+\+|#)*", normalize(text))


def word_features(text):
    words = tokens(text)
    return words + [" ".join(pair) for pair in itertools.pairwise(words)]


def char_features(text):
    return [
        word[index:index + width]
        for word in tokens(text)
        for width in (3, 4)
        for index in range(len(word) - width + 1)
    ]


def pair_features(title, pages):
    terms = set(tokens(title))
    document = set(tokens(" ".join(pages)))
    coverage = len(terms & document) / max(1, len(terms))
    chunks = [part[i:i + 1000] for part in pages for i in range(0, len(part), 1000)]
    overlaps = [len(terms & set(tokens(chunk))) / max(1, len(terms)) for chunk in chunks]
    title_chars = set(char_features(title))
    char_coverage = len(title_chars & set(char_features(" ".join(pages)))) / max(1, len(title_chars))
    return [coverage, char_coverage, max(overlaps, default=0), sum(overlaps) / max(1, len(overlaps))]


@lru_cache(maxsize=1)
def load_model():
    with ARTIFACT.open(encoding="utf-8") as source:
        model = json.load(source)
    if model["version"] != 1:
        raise ValueError("Unexpected model version")
    return model


def course_scores(model, text):
    logits = model["intercept"].copy()
    for branch, analyzer in zip(model["branches"], (word_features, char_features), strict=True):
        features = branch["features"]
        weighted = [
            (features[term], count * features[term][0])
            for term, count in Counter(analyzer(text)).items() if term in features
        ]
        norm = sqrt(sum(value * value for _, value in weighted))
        if norm:
            for (_, *weights), value in weighted:
                for index, coefficient in enumerate(weights):
                    logits[index] += coefficient * value / norm
    highest = max(logits)
    relative = [exp(score - highest) for score in logits]
    total = sum(relative)
    return dict(zip(model["classes"], (score / total for score in relative), strict=True))


def predict(title, course, pages):
    model = load_model()
    if course not in model["classes"] or course == "NON_ACADEMIC":
        return {"status": "INSUFFICIENT_CONFIDENCE"}
    aggregate = course_scores(model, " ".join(pages))
    substantive = [page for page in pages if len(tokens(page)) >= 10]
    votes = [course_scores(model, page) for page in substantive]
    scores = {
        code: (score + sum(vote[code] for vote in votes) / len(votes)) / 2 if votes else score
        for code, score in aggregate.items()
    }
    predicted = max(scores, key=scores.get)
    pair = model["title"]
    logit = pair["intercept"] + sum(
        weight * feature for weight, feature in zip(pair["weights"], pair_features(title, pages), strict=True)
    )
    title_score = 1 / (1 + exp(-logit))
    selected = scores[course]
    if predicted != course and scores[predicted] >= 0.80 and selected <= 0.15:
        status = "NON_ACADEMIC_CONTENT" if predicted == "NON_ACADEMIC" else "COURSE_MISMATCH"
    elif selected >= 0.75 and title_score <= 0.15:
        status = "TITLE_MISMATCH"
    elif selected >= 0.65 and title_score >= 0.65:
        status = "ACCEPTED"
    else:
        status = "INSUFFICIENT_CONFIDENCE"
    return {"status": status, "predicted_course": predicted, "course_score": selected, "title_score": title_score}
