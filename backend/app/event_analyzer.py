import logging
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EventAnalyzer:
    def __init__(self):
        try:
            logger.info("Initializing DistilBERT Zero-Shot Classification Pipeline...")
            # Using bart-large-mnli or distilbert equivalent for stable zero-shot
            self.classifier = pipeline(
                "zero-shot-classification", 
                model="typeform/distilbert-base-uncased-mnli",
                device=-1 # Set to 0 if CUDA GPU is available
            )
            self.model_loaded = True
        except Exception as e:
            logger.error(f"Failed to load DistilBERT model: {e}. Falling back to Rule-Based.")
            self.model_loaded = False

    def extract_themes(self, description: str, candidate_labels: list[str] = None) -> list[str]:
        if not candidate_labels:
            candidate_labels = ["Technology", "Business", "Finance", "Healthcare", "Design", "Marketing", "AI & Data Science"]
        
        if self.model_loaded:
            try:
                result = self.classifier(description, candidate_labels, multi_label=True)
                # Filter themes with confidence scores greater than 35%
                extracted = [label for label, score in zip(result["labels"], result["scores"]) if score > 0.35]
                return extracted if extracted else [candidate_labels[0]]
            except Exception as e:
                logger.error(f"Inference error: {e}. Falling back to keyword search.")
        
        # Rule-based fallback
        matched = []
        for label in candidate_labels:
            if label.lower() in description.lower():
                matched.append(label)
        return matched if matched else ["General Networking"]