# Text Intelligence API

A simple, powerful NLP API built with Python and FastAPI. Provides sentiment analysis, keyword extraction, text summarisation, and readability scoring — all in one call.

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sentiment` | Positive / negative / neutral score |
| POST | `/keywords` | Top keywords from text |
| POST | `/summarise` | Extractive summary |
| POST | `/readability` | Flesch score, grade level, reading time |
| POST | `/analyse` | All of the above in one call |

## Example Request

```bash
curl -X POST "https://your-api-url.com/analyse" \
  -H "Content-Type: application/json" \
  -d '{"text": "This product is absolutely fantastic. I love how easy it is to use and the results are incredible."}'
```

## Example Response

```json
{
  "sentiment": { "sentiment": "positive", "score": 0.8, "confidence": "high" },
  "keywords": { "keywords": ["product", "fantastic", "results", "incredible"], "count": 4 },
  "summary": { "summary": "This product is absolutely fantastic.", "original_word_count": 20, "summary_word_count": 6, "compression_ratio": 0.3 },
  "readability": { "flesch_reading_ease": 72.4, "grade_level": 6.2, "reading_time_seconds": 6, "difficulty": "easy" }
}
```

---

## Deploy in 5 Minutes (Render — free tier)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Set:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Click Deploy — you'll get a live URL

---

## Monetise on RapidAPI

1. Go to [rapidapi.com/provider](https://rapidapi.com/provider) and create an account
2. Click **Add New API** → External API → paste your Render URL
3. Add your 5 endpoints with descriptions
4. Set a pricing plan:
   - **Free tier:** 50 calls/month (attracts users)
   - **Basic:** £4.99/month for 1,000 calls
   - **Pro:** £14.99/month for 10,000 calls
5. Publish — RapidAPI handles billing and throttling automatically

**To hit £200/month:** ~13 Basic subscribers or ~5 Pro subscribers. RapidAPI has 4M+ developers browsing for tools.

---

## Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload
# Visit http://localhost:8000/docs for interactive docs
```
