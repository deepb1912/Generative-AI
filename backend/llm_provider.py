"""Provider-independent LLM integration layer for LifeOps AI.

Supports:
- Google Gemini API (Default, via langchain-google-genai)
- OpenAI API (via langchain-openai)
- Offline Fallback / Mock Mode (for unit tests and environments without API keys)
"""

import os
from typing import List, Optional, Any
from dotenv import load_dotenv

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage

load_dotenv()


class OfflineTestLLM(BaseChatModel):
    """Fallback LLM used when no valid API key is present or in offline testing."""

    model_name: str = "offline-fallback"
    bound_tools: List[Any] = []

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> Any:
        self.bound_tools = list(tools)
        return self

    def _generate(self, messages: List[BaseMessage], stop: Optional[List[str]] = None, **kwargs) -> Any:
        from langchain_core.outputs import ChatGeneration, ChatResult
        
        last_message = messages[-1].content if messages else ""
        
        reply = (
            f"[Offline Mode - No API Key Configured]\n\n"
            f"Processed your request: '{last_message[:120]}'.\n"
            f"To enable real Gemini AI responses, please add your GEMINI_API_KEY to the .env file."
        )
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=reply))])

    @property
    def _llm_type(self) -> str:
        return "offline-test"


class LLMFactory:
    """Factory to instantiate LLM clients based on environment settings."""

    @staticmethod
    def is_valid_gemini_key(key: str) -> bool:
        if not key:
            return False
        clean = key.strip().strip("'\"")
        return bool(clean and clean != "your_gemini_api_key_here" and clean.startswith("AIza") and len(clean) >= 30)

    @staticmethod
    def is_valid_openai_key(key: str) -> bool:
        if not key:
            return False
        clean = key.strip().strip("'\"")
        return bool(clean and clean != "your_openai_api_key_here" and clean.startswith("sk-") and len(clean) >= 20)

    @staticmethod
    def get_llm(temperature: float = 0.2, streaming: bool = False) -> BaseChatModel:
        provider = os.getenv("LLM_PROVIDER", "gemini").lower().strip()
        model_name = os.getenv("LLM_MODEL", "gemini-1.5-flash").strip()

        if provider == "gemini":
            api_key = (os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()).strip("'\"")
            if not LLMFactory.is_valid_gemini_key(api_key):
                return OfflineTestLLM(model_name="gemini-offline")
            
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                return ChatGoogleGenerativeAI(
                    model=model_name or "gemini-1.5-flash",
                    google_api_key=api_key,
                    temperature=temperature,
                    streaming=streaming,
                    convert_system_message_to_human=False
                )
            except Exception as e:
                print(f"[Warning] Failed to initialize Gemini LLM: {e}. Falling back to offline mode.")
                return OfflineTestLLM(model_name="gemini-offline")

        elif provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY", "").strip().strip("'\"")
            if not LLMFactory.is_valid_openai_key(api_key):
                return OfflineTestLLM(model_name="openai-offline")
            
            try:
                from langchain_openai import ChatOpenAI
                return ChatOpenAI(
                    model=model_name or "gpt-4o-mini",
                    api_key=api_key,
                    temperature=temperature,
                    streaming=streaming
                )
            except Exception as e:
                print(f"[Warning] Failed to initialize OpenAI LLM: {e}. Falling back to offline mode.")
                return OfflineTestLLM(model_name="openai-offline")

        else:
            return OfflineTestLLM()

    @staticmethod
    def is_configured() -> bool:
        """Checks if a valid API key has been supplied."""
        provider = os.getenv("LLM_PROVIDER", "gemini").lower().strip()
        if provider == "gemini":
            key = os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
            return LLMFactory.is_valid_gemini_key(key)
        elif provider == "openai":
            key = os.getenv("OPENAI_API_KEY", "").strip()
            return LLMFactory.is_valid_openai_key(key)
        return False
