from __future__ import annotations
from typing import Dict, List, Optional
import json
import os

# Optional: Use LLM if key present
USE_LLM = bool(os.getenv("OPENAI_API_KEY"))

try:
    if USE_LLM:
        from langchain_openai import ChatOpenAI
        from langchain.schema import HumanMessage
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    else:
        llm = None
except Exception:
    llm = None
    USE_LLM = False

NEGATIVE_CUES = ["struggling", "confused", "don't understand", "can't", "difficult", "hard", "stuck"]
QUESTION_CUES = ["?", "how", "why", "what", "help"]

def heuristic_analyze(content: str) -> Dict:
    text = content.lower()
    sentiment = "neutral"
    indicators: List[str] = []

    if any(cue in text for cue in NEGATIVE_CUES):
        sentiment = "confused"
        indicators.append("showing confusion")
    if any(word in text for word in QUESTION_CUES):
        indicators.append("asking questions")
    if len(content) > 280:
        indicators.append("detailed post")

    quality = min(10.0, 4.0 + len(content) / 200.0)
    needs_attention = sentiment in {"negative", "confused"} or "asking questions" in indicators

    return {
        "sentiment": sentiment,
        "quality_score": round(quality, 1),
        "indicators": indicators,
        "needs_attention": needs_attention,
    }

def llm_analyze(content: str) -> Dict:
    if not llm:
        return heuristic_analyze(content)
    prompt = (
        "You analyze a student's forum post. Return JSON with keys: "
        "sentiment in [positive, neutral, negative, confused], "
        "quality_score 0-10, indicators list of short phrases, needs_attention boolean.\n"
        f"Post:\n{content}\n"
        "Respond with only JSON."
    )
    try:
        msg = llm([HumanMessage(content=prompt)])
        data = json.loads(msg.content)
        # sanitize
        data["quality_score"] = float(data.get("quality_score", 5))
        data["indicators"] = [str(x) for x in data.get("indicators", [])]
        data["needs_attention"] = bool(data.get("needs_attention", False))
        data["sentiment"] = str(data.get("sentiment", "neutral"))
        return data
    except Exception:
        return heuristic_analyze(content)

def analyze_forum_post(content: str) -> Dict:
    return llm_analyze(content) if USE_LLM and llm else heuristic_analyze(content)

def generate_personalized_interventions(engagement_score: float, learning_style: Optional[str], recent_indicators: List[str]) -> List[Dict]:
    suggestions: List[Dict] = []
    ls = (learning_style or "").lower()
    low_engagement = engagement_score < 0.5
    confused = any("confusion" in ind for ind in recent_indicators)

    if low_engagement and ls == "visual":
        suggestions.append({
            "type": "Interactive Visual Module",
            "description": "Assign a visual walkthrough with animations on the tough concept.",
            "reason": "Low engagement and visual learner",
            "priority": "high",
        })
    if low_engagement and ls == "auditory":
        suggestions.append({
            "type": "Podcast or Short Lecture",
            "description": "Provide a 10-minute audio summary and Q&A.",
            "reason": "Low engagement and auditory preference",
            "priority": "high",
        })
    if confused:
        suggestions.append({
            "type": "One-on-One Session",
            "description": "Schedule a 30-minute meeting to clarify confusing topics.",
            "reason": "Indicators show confusion in recent posts",
            "priority": "high",
        })
    if not suggestions:
        suggestions.append({
            "type": "Peer Discussion Activity",
            "description": "Join a small group to discuss recent topics and share insights.",
            "reason": "Maintain steady engagement",
            "priority": "medium",
        })
    return suggestions
