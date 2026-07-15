import logging
from transformers import pipeline, set_seed

logger = logging.getLogger(__name__)

class ConversationGenerator:
    def __init__(self):
        try:
            logger.info("Initializing GPT-2 text-generation pipeline...")
            self.generator = pipeline(
                "text-generation", 
                model="gpt2", 
                device=-1
            )
            self.model_loaded = True
            set_seed(42)
        except Exception as e:
            logger.error(f"Failed to load GPT-2 model: {e}. Falling back to template generation.")
            self.model_loaded = False

    def generate_starters(self, themes: list[str], interests: list[str]) -> list[str]:
        theme_str = ", ".join(themes)
        interest_str = ", ".join(interests)
        
        if self.model_loaded:
            prompt = (
                f"You are a stellar communicator attending an event about {theme_str}. "
                f"Your target is to talk about {interest_str}. Generate a highly engaging, "
                f"thought-provoking conversation starter question to break the ice:\n"
                f"Question:"
            )
            try:
                outputs = self.generator(
                    prompt, 
                    max_new_tokens=40, 
                    num_return_sequences=3, 
                    no_repeat_ngram_size=2,
                    do_sample=True,
                    top_k=50,
                    top_p=0.95,
                    pad_token_id=50256
                )
                
                starters = []
                for out in outputs:
                    full_text = out["generated_text"]
                    # Extract the generated portion after our prompt
                    raw_starter = full_text[len(prompt):].strip().split("\n")[0].strip()
                    if len(raw_starter) > 10 and raw_starter not in starters:
                        starters.append(raw_starter)
                
                if starters:
                    return starters
            except Exception as e:
                logger.error(f"Inference error with GPT-2: {e}")

        # Static fallback generator
        starters = [
            f"Given your focus on {interest_str}, how do you think it is changing the landscape of {theme_str}?",
            f"What is the most exciting development you've seen recently in {interest_str}?",
            f"What brought you to this {theme_str} event today? Are you working on something in the {interest_str} space?"
        ]
        return starters