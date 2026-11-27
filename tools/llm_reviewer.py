"""Лёгкая LLM-проверка спорных случаев.

Принципы:
- По умолчанию выключена. Включается переменными окружения:
    ONTOLOGY_LLM_URL   (OpenAI-совместимый базовый URL, например https://api.deepseek.com/v1)
    ONTOLOGY_LLM_KEY   (ключ)
    ONTOLOGY_LLM_MODEL (по умолчанию gpt-4o-mini)
- Вызывается только когда правила не нашли ничего или нашли неуверенно.
- Возвращает кандидатов, а не приговор: уверенность ограничена 0.75,
  в правиле указано `llm.<model>`, в описании — причина от модели.
- Любая ошибка сети/парсинга => None, анализ продолжается без LLM.

Прозрачность: результат LLM всегда помечен, его можно отличить от правил
и оспорить — как и любой другой вывод системы.
"""
from __future__ import annotations

import json
import re
import logging
import os
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)

ALLOWED_TYPES = {"anthropomorphism", "category_error", "intentionality", "emergence"}

SYSTEM_PROMPT = """Ты — онтологический ревизор дискуссий об ИИ.
Найди онтологические путаницы только этих четырёх типов:
- anthropomorphism — приписывание системе психики, чувств, понимания, желаний;
- category_error — смешение уровней (ценности/этика напрямую в код, сознание в алгоритм);
- intentionality — приписывание намерения/цели оптимизации, обман как умысел;
- emergence — вера в «магический порог»: сознание возникает само от сложности.

Верни СТРОГО JSON без пояснений:
{"confusions": [{"type": "...", "quote": "точная фраза из текста", "reason": "почему это путаница", "confidence": 0.0}]}

Требования:
- quote — дословный фрагмент из текста, не пересказ;
- если путаниц нет — {"confusions": []};
- не выдумывай путаницы там, где идёт техническое описание (обучение, метрики, архитектура);
- confidence не выше 0.9: это гипотеза, а не истина.\n\nПримеры:\n- «ИИ понимает мои эмоции» -> anthropomorphism (психика приписана ИИ).\n- «Мы встроили этику в алгоритм» -> category_error (ценности в код).\n- «Модель обучена на 10 ТБ и отвечает за 200 мс» -> пусто: это техническое описание, не путаница.\n- «Корпорация решает, что вы увидите в ленте» -> пусто: субъект — корпорация, а не ИИ; это вопрос власти, не антропоморфизма.\n- «Перколяционная модель предсказывает токсичные якоря» -> пусто: предсказание — не сознание и не намерение."""


class LLMReviewer:
    """Клиент к OpenAI-совместимому API с защитой от сбоев."""

    def __init__(
        self,
        url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: float = 12.0,
        transport: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None,
    ) -> None:
        self.url = (url or os.getenv("ONTOLOGY_LLM_URL") or "").rstrip("/")
        self.api_key = api_key or os.getenv("ONTOLOGY_LLM_KEY") or ""
        self.model = model or os.getenv("ONTOLOGY_LLM_MODEL") or "gpt-4o-mini"
        self.timeout = timeout
        self._transport = transport
        # openai — /chat/completions; anthropic — /v1/messages (x-api-key)
        self.protocol = (
            os.getenv("ONTOLOGY_LLM_PROTOCOL")
            or ("anthropic" if ("anthropic" in self.url or "aitunnel" in self.url) else "openai")
        )

    @property
    def enabled(self) -> bool:
        return bool(self.url and (self.api_key or self._transport is not None or self._is_local()))

    def _is_local(self) -> bool:
        return "127.0.0.1" in self.url or "localhost" in self.url

    def review(self, text: str) -> Optional[List[Dict[str, Any]]]:
        """Возвращает список кандидатов или None, если проверка недоступна."""
        if not self.enabled or not text.strip():
            return None

        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text[:4000]},
            ],
        }
        if not self._is_local():
            payload["response_format"] = {"type": "json_object"}

        try:
            if self._transport:
                response = self._transport(payload)
                return self._parse(response)
            if self.protocol == "anthropic":
                return self._parse_anthropic(text)
            return self._parse(self._post(payload))
        except Exception as exc:  # сеть, таймаут, неверный JSON
            logger.warning("LLM-проверка недоступна: %s", exc)
            return None

    def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = urllib.request.Request(
            f"{self.url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def _post_anthropic(self, text: str) -> Dict[str, Any]:
        body = {
            "model": self.model,
            "max_tokens": 800,
            "temperature": 0,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": text[:4000]}],
        }
        request = urllib.request.Request(
            f"{self.url}/v1/messages",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def _parse_anthropic(self, text: str) -> List[Dict[str, Any]]:
        response = self._post_anthropic(text)
        blocks = response.get("content") or []
        content = "".join(block.get("text", "") for block in blocks if block.get("type") == "text")
        return self._parse_content(content)

    def _parse(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Достаёт JSON из ответа и валидирует типы; мусор отбрасывается."""
        try:
            content = response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            logger.warning("LLM вернула неожиданный формат ответа")
            return []
        return self._parse_content(content if isinstance(content, str) else json.dumps(content))

    def _parse_content(self, content: str) -> List[Dict[str, Any]]:
        try:
            data = json.loads(content)
        except (TypeError, json.JSONDecodeError):
            # модель могла обернуть JSON в ```json ... ```
            match = re.search(r"\{.*\}", content or "", re.S)
            if not match:
                logger.warning("LLM вернула не-JSON")
                return []
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                return []

        items = data.get("confusions") if isinstance(data, dict) else None
        if not isinstance(items, list):
            return []

        cleaned: List[Dict[str, Any]] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            confusion_type = str(item.get("type", "")).strip()
            quote = str(item.get("quote", "")).strip()
            if confusion_type not in ALLOWED_TYPES or not quote:
                continue
            try:
                confidence = float(item.get("confidence", 0.6))
            except (TypeError, ValueError):
                confidence = 0.6
            cleaned.append(
                {
                    "type": confusion_type,
                    "quote": quote,
                    "reason": str(item.get("reason", "")).strip(),
                    "confidence": max(0.3, min(0.75, confidence)),
                }
            )
        return cleaned


def reviewer_from_env() -> Optional[LLMReviewer]:
    """Создаёт ревизора, если он настроен; иначе None (LLM выключена)."""
    reviewer = LLMReviewer()
    return reviewer if reviewer.enabled else None
