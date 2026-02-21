from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
import re
from collections import Counter
import math

app = FastAPI(
    title="Text Intelligence API",
    description="NLP features in one simple API: sentiment, keywords, summarisation, readability.",
    version="1.0.0"
)

# --- Models ---

class TextRequest(BaseModel):
    text: str

class SentimentResponse(BaseModel):
    sentiment: str
    score: float
    confidence: str

class KeywordsResponse(BaseModel):
    keywords: list[str]
    count: int

class SummaryResponse(BaseModel):
    summary: str
    original_word_count: int
    summary_word_count: int
    compression_ratio: float

class ReadabilityResponse(BaseModel):
    flesch_reading_ease: float
    grade_level: float
    reading_time_seconds: int
    difficulty: str

class AnalyseResponse(BaseModel):
    sentiment: SentimentResponse
    keywords: KeywordsResponse
    summary: SummaryResponse
    readability: ReadabilityResponse

# --- NLP Helpers ---

POSITIVE_WORDS = set([
    "good","great","excellent","amazing","wonderful","fantastic","superb","love","best",
    "happy","positive","perfect","brilliant","outstanding","exceptional","awesome",
    "beautiful","nice","enjoy","pleased","glad","thrilled","delight","impressive",
    "incredible","remarkable","splendid","magnificent","marvelous","fabulous"
])

NEGATIVE_WORDS = set([
    "bad","terrible","awful","horrible","worst","hate","poor","negative","ugly",
    "disappointing","dreadful","atrocious","disgusting","appalling","miserable",
    "pathetic","useless","failure","broken","wrong","annoying","frustrating",
    "inferior","mediocre","lousy","abysmal","pitiful","tragic","disaster"
])

STOP_WORDS = set([
    "the","a","an","and","or","but","in","on","at","to","for","of","with",
    "by","from","is","was","are","were","be","been","being","have","has","had",
    "do","does","did","will","would","could","should","may","might","shall",
    "this","that","these","those","i","you","he","she","it","we","they",
    "me","him","her","us","them","my","your","his","its","our","their",
    "what","which","who","when","where","why","how","not","no","as","if","then"
])

def tokenize(text: str) -> list[str]:
    return re.findall(r'\b[a-zA-Z]+\b', text.lower())

def get_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s.strip()]

def analyse_sentiment(text: str) -> SentimentResponse:
    words = tokenize(text)
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)
    total = pos + neg
    if total == 0:
        return SentimentResponse(sentiment="neutral", score=0.0, confidence="low")
    score = (pos - neg) / total
    sentiment = "positive" if score > 0.1 else "negative" if score < -0.1 else "neutral"
    confidence = "high" if abs(score) > 0.5 else "medium" if abs(score) > 0.2 else "low"
    return SentimentResponse(sentiment=sentiment, score=round(score, 3), confidence=confidence)

def extract_keywords(text: str, top_n: int = 10) -> KeywordsResponse:
    words = tokenize(text)
    filtered = [w for w in words if w not in STOP_WORDS and len(w) > 3]
    freq = Counter(filtered)
    keywords = [w for w, _ in freq.most_common(top_n)]
    return KeywordsResponse(keywords=keywords, count=len(keywords))

def summarise(text: str, ratio: float = 0.3) -> SummaryResponse:
    sentences = get_sentences(text)
    words = tokenize(text)
    original_wc = len(words)
    if len(sentences) <= 2:
        return SummaryResponse(
            summary=text,
            original_word_count=original_wc,
            summary_word_count=original_wc,
            compression_ratio=1.0
        )
    word_freq = Counter([w for w in tokenize(text) if w not in STOP_WORDS])
    def score_sentence(s):
        return sum(word_freq.get(w, 0) for w in tokenize(s))
    scored = sorted(enumerate(sentences), key=lambda x: score_sentence(x[1]), reverse=True)
    n = max(1, math.ceil(len(sentences) * ratio))
    selected = sorted(scored[:n], key=lambda x: x[0])
    summary = " ".join(s for _, s in selected)
    summary_wc = len(tokenize(summary))
    return SummaryResponse(
        summary=summary,
        original_word_count=original_wc,
        summary_word_count=summary_wc,
        compression_ratio=round(summary_wc / original_wc, 2) if original_wc else 1.0
    )

def readability(text: str) -> ReadabilityResponse:
    sentences = get_sentences(text)
    words = tokenize(text)
    if not sentences or not words:
        raise HTTPException(status_code=400, detail="Text too short to analyse.")
    syllables = sum(max(1, len(re.findall(r'[aeiou]', w))) for w in words)
    asl = len(words) / len(sentences)
    asw = syllables / len(words)
    fre = 206.835 - 1.015 * asl - 84.6 * asw
    fre = round(max(0, min(100, fre)), 1)
    grade = round(0.39 * asl + 11.8 * asw - 15.59, 1)
    reading_time = max(1, round(len(words) / 3))  # ~200 wpm → seconds
    if fre >= 70:
        difficulty = "easy"
    elif fre >= 50:
        difficulty = "medium"
    else:
        difficulty = "hard"
    return ReadabilityResponse(
        flesch_reading_ease=fre,
        grade_level=grade,
        reading_time_seconds=reading_time,
        difficulty=difficulty
    )

# --- Routes ---

@app.get("/")
def root():
    return {"message": "Text Intelligence API is running. Visit /docs for usage."}

@app.post("/sentiment", response_model=SentimentResponse, summary="Analyse sentiment of text")
def sentiment_endpoint(body: TextRequest):
    if len(body.text.strip()) < 5:
        raise HTTPException(status_code=400, detail="Text too short.")
    return analyse_sentiment(body.text)

@app.post("/keywords", response_model=KeywordsResponse, summary="Extract top keywords from text")
def keywords_endpoint(body: TextRequest, top_n: int = 10):
    if len(body.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text too short.")
    return extract_keywords(body.text, top_n=min(top_n, 50))

@app.post("/summarise", response_model=SummaryResponse, summary="Summarise text")
def summarise_endpoint(body: TextRequest, ratio: float = 0.3):
    if len(body.text.strip()) < 30:
        raise HTTPException(status_code=400, detail="Text too short to summarise.")
    if not (0.1 <= ratio <= 0.9):
        raise HTTPException(status_code=400, detail="ratio must be between 0.1 and 0.9")
    return summarise(body.text, ratio=ratio)

@app.post("/readability", response_model=ReadabilityResponse, summary="Score text readability")
def readability_endpoint(body: TextRequest):
    return readability(body.text)

@app.post("/analyse", response_model=AnalyseResponse, summary="Run all analyses in one call")
def analyse_endpoint(body: TextRequest):
    if len(body.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text too short.")
    return AnalyseResponse(
        sentiment=analyse_sentiment(body.text),
        keywords=extract_keywords(body.text),
        summary=summarise(body.text),
        readability=readability(body.text)
    )
