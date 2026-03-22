from dotenv import load_dotenv
import os
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI

class Config():
    AGENT_NAME: str = os.environ.get("AGENT_NAME")
    MODEL: str = os.environ.get("MODEL")
    TEMPERATURE: float = 0.0

    def get_model(self) -> ChatGoogleGenerativeAI:
        """Initialize and return the configured Google Gemini chat model."""
        return ChatGoogleGenerativeAI(
            model=self.MODEL,
            temperature=self.TEMPERATURE
        )



config = Config()