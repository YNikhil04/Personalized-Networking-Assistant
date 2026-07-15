import logging
import wikipediaapi

logger = logging.getLogger(__name__)

class FactChecker:
    def __init__(self):
        # Wikimedia Foundation requests a descriptive User-Agent
        self.wiki = wikipediaapi.Wikipedia(
            user_agent="PersonalizedNetworkingAssistant/1.0 (contact@example.com)",
            language="en"
        )

    def verify_term(self, term: str) -> dict:
        if not term or len(term.strip()) < 2:
            return {"verified": False, "summary": "No term requested.", "url": ""}
            
        try:
            page = self.wiki.page(term.strip())
            if page.exists():
                # Get a brief 2-3 sentence summary
                sentences = page.summary.split(".")[:3]
                summary = ".".join(sentences) + "."
                return {
                    "verified": True,
                    "summary": summary,
                    "url": page.fullurl
                }
            else:
                return {
                    "verified": False,
                    "summary": f"Could not find any verified Wikipedia entry for '{term}'.",
                    "url": ""
                }
        except Exception as e:
            logger.error(f"Wikipedia lookup failure: {e}")
            return {
                "verified": False,
                "summary": "The fact checking lookup service is currently unavailable.",
                "url": ""
            }