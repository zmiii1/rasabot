from __future__ import annotations
from typing import Any, Dict, List, Text
from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.recipes.default_recipe import DefaultV1Recipe
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
import langdetect
import logging

logger = logging.getLogger(__name__)

@DefaultV1Recipe.register(
    component_types=["nlp"]
)
class LanguageDetector(GraphComponent):
    """Custom component for detecting language of user input."""

    @classmethod
    def create(
        cls,
        config: Dict[Text, Any],
        execution_context: ExecutionContext,
    ) -> LanguageDetector:
        langdetect.DetectorFactory.seed = 0
        return cls(config)

    def __init__(self, config: Dict[Text, Any]) -> None:
        self._config = config

    def train(
        self,
        training_data: TrainingData,
    ) -> None:
        """No training needed for language detection."""
        pass

    def process(self, messages: List[Message]) -> List[Message]:
        for message in messages:
            text = message.get("text", "")
            if not text:
                continue
            try:
                detected_langs = langdetect.detect_langs(text)
                primary_lang = detected_langs[0]
                lang_code = primary_lang.lang
                confidence = primary_lang.prob

                lang_mapping = {
                    'id': 'indonesian',
                    'en': 'english',
                    'ms': 'malay',
                    'jw': 'javanese',
                }

                message.set("language", lang_mapping.get(lang_code, lang_code))
                message.set("language_code", lang_code)
                message.set("language_confidence", confidence)
                logger.debug(f"Detected language: {lang_code} ({confidence})")
            except Exception as e:
                logger.warning(f"Language detection failed: {e}")
                message.set("language", "indonesian")
                message.set("language_code", "id")
                message.set("language_confidence", 0.5)
        return messages
