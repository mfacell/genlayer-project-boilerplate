# { "Depends": "py-genlayer:test" }

from genlayer import *


class MoodOracle(gl.Contract):
    """An intelligent contract that judges the mood of a message.

    Anyone can submit a short message. Validators use an LLM to
    classify its mood as positive, negative, or neutral, and the
    contract keeps a running tally of every verdict.
    """

    positive: u256
    negative: u256
    neutral: u256
    last_message: str
    last_mood: str

    def __init__(self):
        self.positive = u256(0)
        self.negative = u256(0)
        self.neutral = u256(0)
        self.last_message = ""
        self.last_mood = ""

    @gl.public.write
    def judge(self, message: str) -> str:
        def classify() -> str:
            prompt = (
                "Classify the mood of this message as exactly one word: "
                "positive, negative, or neutral.\n\n"
                f"Message: {message}"
            )
            result = gl.nondet.exec_prompt(prompt).strip().lower()
            for mood in ("positive", "negative", "neutral"):
                if mood in result:
                    return mood
            return "neutral"

        mood = gl.eq_principle.strict_eq(classify)
        if mood == "positive":
            self.positive += u256(1)
        elif mood == "negative":
            self.negative += u256(1)
        else:
            self.neutral += u256(1)
        self.last_message = message
        self.last_mood = mood
        return mood

    @gl.public.view
    def tally(self) -> dict:
        return {
            "positive": int(self.positive),
            "negative": int(self.negative),
            "neutral": int(self.neutral),
            "last_message": self.last_message,
            "last_mood": self.last_mood,
        }
