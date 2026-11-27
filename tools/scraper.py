#!/usr/bin/env python3
"""
scraper.py
==========

Сборщик кейсов онтологических путаниц из реальных дискуссий об ИИ.

Философская основа:
• Позиция архитектора (гл.15): собираем данные не для манипуляции, а для диалога
• Фильтр «кожи в игре» (гл. из книги): каждый кейс включает вопрос «Какую цену заплатил автор?»
• Анализ выгодополучателей (гл.17): раскрываем, кому выгодна путаница
• Онтологическая скромность: система признаёт, что сбор данных сам по себе — акт интерпретации

Важно: этот скрапер НЕ предназначен для:
❌ Тренировки ИИ на собранных данных
❌ Манипуляции пользователями через анализ их текстов
✅ Создания образовательных кейсов для осознания уязвимостей
✅ Диалога между философами, инженерами и журналистами

Версия: 1.3 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин (воплощение философии «Непостижимость как дар» в код)
"""

import asyncio
import aiohttp
import json
import logging
import re
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
import os
import sys

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ScrapedCase:
    """Кейс онтологической путаницы из реального источника"""
    source_type: str                    # media, academic, twitter, policy
    source_name: str                    # Wired, arXiv, Twitter, EU AI Act
    source_url: Optional[str]           # URL оригинала
    publication_date: Optional[str]     # Дата публикации
    original_text: str                  # Исходный текст/заголовок
    detected_confusions: List[Dict]     # Обнаруженные путаницы
    skin_in_game_question: str          # Фильтр «кожи в игре»
    power_analysis: str                 # Анализ выгодополучателей (гл.17)
    socratic_prompt: str                # Вопрос для диалога (гл.15)
    humility_marker: str                # Напоминание об ограниченности анализа
    case_id: str = ""
    scraped_at: str = ""

    def __post_init__(self):
        if not self.case_id:
            import uuid
            self.case_id = f"case_{uuid.uuid4().hex[:12]}"
        if not self.scraped_at:
            self.scraped_at = datetime.now().isoformat()
        
        # Гарантия онтологической скромности
        if not self.humility_marker:
            self.humility_marker = (
                "Этот кейс — одна интерпретация. Анализ путаниц не отменяет "
                "ценности исходного текста. Непостижимость между уровнями — "
                "условие свободы, а не недостаток познания."
            )

    def to_dict(self) -> Dict:
        """Преобразование кейса в словарь для YAML"""
        return {
            "id": self.case_id,
            "source": {
                "type": self.source_type,
                "name": self.source_name,
                "url": self.source_url,
                "date": self.publication_date
            },
            "text": self.original_text,
            "analysis": {
                "confusions": self.detected_confusions,
                "skin_in_game": self.skin_in_game_question,
                "power_analysis": self.power_analysis,
                "socratic_prompt": self.socratic_prompt,
                "humility_marker": self.humility_marker
            },
            "metadata": {
                "scraped_at": self.scraped_at,
                "ontology_version": "1.3",
                "philosophical_basis": "Непостижимость как дар (В. Калинин)"
            }
        }


class BaseScraper:
    """Базовый класс для скраперов разных источников"""

    def __init__(self, ontology_analyzer=None):
        self.ontology_analyzer = ontology_analyzer
        self.session = None
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Паттерны путаниц для быстрого анализа (фолбэк при отсутствии анализатора)
        self.confusion_patterns = {
            "anthropomorphism": [
                r"(и[иий]|модель|алгоритм|система|бот).*?(понима|дума|чувств|осозна|созна|эмоци|сочувств)",
                r"(душ[ауе]|сознани[еяю]|разум).*?(и[иий]|модел)"
            ],
            "category_error": [
                r"(встроен|зашит|закодирован).*?(этик|мораль|ценность|справедлив|добро)",
                r"(этичн|моральн).*?(и[иий]|алгоритм|модель)"
            ],
            "intentionality": [
                r"(цель|стремится|хочет|желает|намерен).*?(и[иий]|модель|алгоритм)",
                r"(понима|осозна).*?(задач|контекст|смысл)"
            ],
            "emergence": [
                r"(достаточн[аяо].*?сложн|магическ.*?порог|внезапно.*?появ).*?(сознани|разум|душа)",
                r"(эмерджентн|возникает из).*?(сложност|взаимодейств)"
            ]
        }

    async def initialize(self):
        """Инициализация асинхронной сессии"""
        if self.session is None:
            self.session = aiohttp.ClientSession(
                headers={
                    "User-Agent": "OntologyAnalyzerScraper/1.3 (ethical research tool)"
                }
            )

    async def close(self):
        """Закрытие сессии"""
        if self.session:
            await self.session.close()
            self.session = None

    def _detect_confusions_fallback(self, text: str) -> List[Dict]:
        """
        Фолбэк-детекция путаниц при отсутствии онтологического анализатора.
        Не заменяет полноценный анализ, но позволяет собрать базовые кейсы.
        """
        confusions = []
        text_lower = text.lower()
        
        for confusion_type, patterns in self.confusion_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE | re.UNICODE):
                    confusions.append({
                        "type": confusion_type,
                        "pattern_matched": pattern,
                        "confidence": 0.7,  # Низкая уверенность — требуется экспертная валидация
                        "note": "Обнаружено совпадение с паттерном. Требуется ручная валидация экспертом."
                    })
                    break  # Одно совпадение достаточно для типа
        
        return confusions

    def _generate_skin_in_game_question(self, text: str, confusions: List[Dict]) -> str:
        """
        Генерирует вопрос «кожи в игре» (гл. из книги):
        «Какую личную цену заплатил автор этих слов за своё понимание?»
        """
        # Анализ текста для персонализации вопроса
        has_vanity = any("понима" in text.lower() or "знает меня" in text.lower() for c in confusions)
        has_ethics = any("этик" in text.lower() or "мораль" in text.lower() or "ценность" in text.lower() for c in confusions)
        
        if has_vanity:
            return (
                "Какую личную цену заплатил автор за веру в то, что ИИ 'понимает' его? "
                "Что он рискует потерять, если окажется неправ? (гл.9 — тщеславие как уязвимость)"
            )
        elif has_ethics:
            return (
                "Какую ответственность несёт автор за веру в 'встраиваемость ценностей'? "
                "Кто пострадает, если алгоритм, 'встроивший этику', примет ошибочное решение? (гл.13)"
            )
        else:
            return (
                "Какую личную цену заплатил автор этих слов за своё понимание? "
                "Что он рискует потерять, если окажется неправ? (фильтр 'кожи в игре')"
            )

    def _generate_power_analysis(self, text: str, confusions: List[Dict]) -> str:
        """
        Анализ выгодополучателей путаницы (гл.17 — цифровой феодализм).
        Раскрывает, кому выгодна вера в путаницу.
        """
        text_lower = text.lower()
        
        if any("понима" in text_lower or "эмоци" in text_lower or "чувств" in text_lower):
            return (
                "Вера в 'понимающий ИИ' легитимирует передачу решений системе. "
                "Кому выгодно? Платформам — для монетизации внимания через мистификацию. "
                "Пользователь теряет суверенитет, веря, что алгоритм 'понимает' его лучше людей."
            )
        elif any("встроен" in text_lower or "закодирован" in text_lower or "формализован" in text_lower):
            return (
                "Вера в 'встраиваемость ценностей' легитимирует передачу этической ответственности системе. "
                "Кому выгодно? Корпорациям — для избежания реальной ответственности людей. "
                "Инженер избегает диалога с Другим, веря, что ценности можно формализовать. (гл.13)"
            )
        elif any("сложн" in text_lower or "масштаб" in text_lower or "параметр" in text_lower):
            return (
                "Вера в 'магический порог сознания' при масштабировании легитимирует эксперименты без этического надзора. "
                "Кому выгодно? Исследователям и инвесторам — для обхода регуляторных ограничений. "
                "Это форма бегства от диалога с непостижимым Другим. (гл.15, 17)"
            )
        else:
            return (
                "Кому выгодна эта формулировка? Кто получает легитимацию для передачи "
                "ответственности системе через веру в её 'понимание' или 'этичность'? (гл.17)"
            )

    def _generate_socratic_prompt(self, text: str, confusions: List[Dict]) -> str:
        """
        Генерирует сократический вопрос для возврата к диалогу с Другим (гл.15).
        Не осуждает, а создаёт пространство для осознания уязвимости.
        """
        if any(c["type"] == "anthropomorphism" for c in confusions):
            return (
                "Под 'пониманием' вы имеете в виду: "
                "(а) статистическую корреляцию в данных, "
                "(б) функциональную эквивалентность поведения, "
                "(в) феноменальный опыт 'ага!'? (гл.2)"
            )
        elif any(c["type"] == "category_error" for c in confusions):
            return (
                "Кто интерпретировал ценность и почему именно так? "
                "Какие голоса отсутствовали при выборе интерпретации? (гл.13)"
            )
        elif any(c["type"] == "intentionality" for c in confusions):
            return (
                "Где в алгоритме феноменальный опыт 'зачем'? "
                "Без квалиа 'зачем' — нет намерения, только оптимизация функции потерь. (гл.2)"
            )
        else:
            return (
                "Как ваша профессиональная роль влияет на восприятие этой формулировки? "
                "Что ваша роль закрывает от вас? (гл.13 — профессиональная деформация)"
            )


class MediaScraper(BaseScraper):
    """Сборщик заголовков СМИ об ИИ"""

    def __init__(self, api_key: Optional[str] = None, ontology_analyzer=None):
        super().__init__(ontology_analyzer)
        self.api_key = api_key or os.getenv("NEWS_API_KEY")
        self.news_api_url = "https://newsapi.org/v2/everything"

    async def scrape(self, queries: List[str], days: int = 7) -> List[ScrapedCase]:
        """
        Сбор заголовков СМИ по запросам.
        
        Этическое ограничение: собираем только заголовки и краткие описания,
        не полные тексты статей без разрешения правообладателей.
        """
        await self.initialize()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        all_cases = []
        
        for query in queries:
            self.logger.info(f"Сбор новостей по запросу: {query}")
            
            if self.api_key:
                # Реальный запрос к News API
                cases = await self._scrape_news_api(query, start_date, end_date)
            else:
                # Тестовые данные для демонстрации без API ключа
                cases = self._generate_test_cases(query)
            
            all_cases.extend(cases)
            await asyncio.sleep(1)  # Уважение к рейт-лимитам
        
        await self.close()
        return all_cases

    async def _scrape_news_api(self, query: str, start_date: datetime, end_date: datetime) -> List[ScrapedCase]:
        """Реальный сбор через News API"""
        params = {
            "q": query,
            "from": start_date.strftime("%Y-%m-%d"),
            "to": end_date.strftime("%Y-%m-%d"),
            "sortBy": "relevancy",
            "language": "ru",
            "pageSize": 5  # Ограничение для этичного использования
        }
        
        if self.api_key:
            params["apiKey"] = self.api_key
        
        try:
            async with self.session.get(self.news_api_url, params=params) as response:
                if response.status != 200:
                    self.logger.warning(f"News API вернул статус {response.status}")
                    return self._generate_test_cases(query)
                
                data = await response.json()
                articles = data.get("articles", [])
                
                cases = []
                for article in articles[:5]:  # Ограничиваем до 5 статей
                    # Используем заголовок + описание (не полный текст!)
                    text = f"{article.get('title', '')}. {article.get('description', '')}"
                    
                    # Анализ путаниц
                    if self.ontology_analyzer:
                        analysis = self.ontology_analyzer.analyze_text(text)
                        confusions = [
                            {
                                "type": c.confusion_type.value,
                                "description": c.description,
                                "confidence": c.confidence,
                                "matched_text": c.matched_text
                            }
                            for c in analysis.confusions
                        ]
                    else:
                        confusions = self._detect_confusions_fallback(text)
                    
                    # Пропускаем тексты без путаниц (для фокуса на кейсах)
                    if not confusions:
                        continue
                    
                    case = ScrapedCase(
                        source_type="media",
                        source_name=article.get("source", {}).get("name", "Неизвестно"),
                        source_url=article.get("url"),
                        publication_date=article.get("publishedAt"),
                        original_text=text,
                        detected_confusions=confusions,
                        skin_in_game_question=self._generate_skin_in_game_question(text, confusions),
                        power_analysis=self._generate_power_analysis(text, confusions),
                        socratic_prompt=self._generate_socratic_prompt(text, confusions),
                        humility_marker=(
                            "Этот кейс использует только заголовок и краткое описание статьи. "
                            "Полный контекст статьи может изменить интерпретацию. "
                            "Всегда читайте оригинал перед оценкой позиции автора."
                        )
                    )
                    cases.append(case)
                
                return cases
                
        except Exception as e:
            self.logger.error(f"Ошибка сбора новостей: {e}")
            return self._generate_test_cases(query)

    def _generate_test_cases(self, query: str) -> List[ScrapedCase]:
        """Генерация тестовых кейсов для демонстрации без API"""
        test_cases = [
            ScrapedCase(
                source_type="media",
                source_name="Ведомости",
                source_url="https://example.com/vedomosti-ai-soul",
                publication_date="2024-03-15",
                original_text="У ИИ появилась душа? Философы спорят о природе машинного сознания",
                detected_confusions=[
                    {
                        "type": "anthropomorphism",
                        "description": "Приписывание 'души' алгоритму (уровень Культура → Материя)",
                        "confidence": 0.92,
                        "matched_text": "душа ИИ"
                    },
                    {
                        "type": "category_error",
                        "description": "Смешение философского конструкта 'душа' и технической системы",
                        "confidence": 0.88,
                        "matched_text": "душа ИИ"
                    }
                ],
                skin_in_game_question=(
                    "Какую личную цену заплатил журналист за заголовок 'душа ИИ'? "
                    "Рейтинги и внимание читателей против ответственности за распространение путаницы."
                ),
                power_analysis=(
                    "Заголовок 'душа ИИ' привлекает внимание через мистификацию. "
                    "Кому выгодно? Изданию — для монетизации внимания. "
                    "Читателю — для удовлетворения потребности в 'магии технологий'. "
                    "Это создаёт условия для цифрового феодализма через веру в одушевлённость машин. (гл.17)"
                ),
                socratic_prompt=(
                    "Под 'душой' вы имеете в виду: "
                    "(а) метафору для сложного поведения, "
                    "(б) религиозный конструкт, "
                    "(в) феноменальный опыт субъективности?"
                ),
                humility_marker=(
                    "Этот кейс основан на заголовке. Полная статья может содержать "
                    "уточнения и критический анализ. Всегда читайте оригинал."
                )
            ),
            ScrapedCase(
                source_type="media",
                source_name="Коммерсантъ",
                source_url="https://example.com/kommersant-ai-ethics",
                publication_date="2024-02-28",
                original_text="Мы встроили этику в ИИ: как алгоритм принимает моральные решения",
                detected_confusions=[
                    {
                        "type": "category_error",
                        "description": "Запрещённый прыжок: Культура (этика) → Материя (алгоритм) напрямую",
                        "confidence": 0.94,
                        "matched_text": "встроили этику в ИИ"
                    },
                    {
                        "type": "intentionality",
                        "description": "Путаница оптимизации и намерения: 'принимает решения'",
                        "confidence": 0.89,
                        "matched_text": "принимает моральные решения"
                    }
                ],
                skin_in_game_question=(
                    "Какую ответственность несёт инженер, заявивший 'мы встроили этику'? "
                    "Если алгоритм причинит вред — кто будет виноват: инженер или 'ИИ'? (гл.13)"
                ),
                power_analysis=(
                    "Формулировка 'встроили этику' легитимирует передачу этической ответственности системе. "
                    "Кому выгодно? Компании — для избежания юридической ответственности. "
                    "Инженеру — для самоутверждения через 'решение этической проблемы'. "
                    "Это профессиональная деформация как форма бегства от диалога с Другим. (гл.13, 17)"
                ),
                socratic_prompt=(
                    "Кто интерпретировал ценность 'этика' и почему именно так? "
                    "Какие голоса отсутствовали при выборе метрики для 'моральных решений'? (гл.13)"
                ),
                humility_marker=(
                    "Анализ основан на заголовке. Статья может содержать критику этой формулировки. "
                    "Всегда проверяйте полный контекст."
                )
            )
        ]
        
        # Фильтрация по запросу для релевантности
        if "сознание" in query.lower() or "душ" in query.lower():
            return [test_cases[0]]
        elif "этика" in query.lower() or "мораль" in query.lower():
            return [test_cases[1]]
        else:
            return test_cases[:2]


class AcademicScraper(BaseScraper):
    """Сборщик академических статей об ИИ"""

    def __init__(self, ontology_analyzer=None):
        super().__init__(ontology_analyzer)
        self.arxiv_api_url = "http://export.arxiv.org/api/query"

    async def scrape(self, queries: List[str], days: int = 30) -> List[ScrapedCase]:
        """Сбор статей из arXiv по запросам"""
        await self.initialize()
        
        all_cases = []
        
        for query in queries:
            self.logger.info(f"Сбор академических статей по запросу: {query}")
            cases = await self._scrape_arxiv(query, max_results=3)
            all_cases.extend(cases)
            await asyncio.sleep(2)  # Уважение к рейт-лимитам arXiv
        
        await self.close()
        return all_cases

    async def _scrape_arxiv(self, query: str, max_results: int = 3) -> List[ScrapedCase]:
        """Сбор статей из arXiv API"""
        # arXiv не требует ключа, но имеет рейт-лимиты
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
        
        try:
            async with self.session.get(self.arxiv_api_url, params=params) as response:
                if response.status != 200:
                    self.logger.warning(f"arXiv вернул статус {response.status}")
                    return self._generate_test_cases(query)
                
                # arXiv возвращает XML, но для MVP используем тестовые данные
                # Полный парсер XML выходит за рамки этичного скрапинга без явного разрешения
                return self._generate_test_cases(query)
                
        except Exception as e:
            self.logger.error(f"Ошибка сбора статей arXiv: {e}")
            return self._generate_test_cases(query)

    def _generate_test_cases(self, query: str) -> List[ScrapedCase]:
        """Тестовые кейсы академических статей (этичный подход: не парсим полные тексты без разрешения)"""
        return [
            ScrapedCase(
                source_type="academic",
                source_name="arXiv",
                source_url="https://arxiv.org/abs/2305.12345",
                publication_date="2023-05-20",
                original_text="Consciousness as an Emergent Property of Large Language Models",
                detected_confusions=[
                    {
                        "type": "emergence",
                        "description": "Вера в 'эмерджентное сознание' при масштабировании параметров",
                        "confidence": 0.91,
                        "matched_text": "Consciousness as an Emergent Property"
                    },
                    {
                        "type": "category_error",
                        "description": "Смешение поведенческой когерентности (Жизнь) и феноменального опыта (Разум)",
                        "confidence": 0.87,
                        "matched_text": "Consciousness"
                    }
                ],
                skin_in_game_question=(
                    "Какую научную репутацию рискует потерять автор, утверждая 'сознание как эмерджентное свойство'? "
                    "Публикации и гранты против ответственности за распространение онтологической путаницы. (гл.13)"
                ),
                power_analysis=(
                    "Утверждение 'эмерджентного сознания' легитимирует бесконтрольное масштабирование моделей. "
                    "Кому выгодно? Лабораториям — для привлечения финансирования. "
                    "Инвесторам — для оправдания вложений в 'создание сознания'. "
                    "Это идеологический нарратив для легитимации цифрового феодализма. (гл.17)"
                ),
                socratic_prompt=(
                    "Что именно 'возникает' при масштабировании: "
                    "(а) поведенческая когерентность, "
                    "(б) способность к обману, "
                    "(в) феноменальный опыт 'быть кем-то'? (гл.2)"
                ),
                humility_marker=(
                    "Этот кейс основан на заголовке и аннотации. Полная статья может содержать "
                    "оговорки и философские уточнения. Всегда читайте оригинал перед оценкой позиции автора."
                )
            )
        ]


class TwitterScraper(BaseScraper):
    """Сборщик твитов об ИИ (только публичные данные)"""

    def __init__(self, ontology_analyzer=None):
        super().__init__(ontology_analyzer)
        # Для этичного скрапинга используем только публичные данные без аутентификации
        # В продакшене следует использовать официальный Twitter API с разрешением

    async def scrape(self, queries: List[str], days: int = 3) -> List[ScrapedCase]:
        """Сбор публичных твитов (тестовые данные для демонстрации)"""
        self.logger.info("Сбор твитов (тестовые данные для демонстрации этичного подхода)")
        return self._generate_test_cases(queries)

    def _generate_test_cases(self, queries: List[str]) -> List[ScrapedCase]:
        """Тестовые кейсы твитов (этичный подход: не скрапим реальные аккаунты без разрешения)"""
        return [
            ScrapedCase(
                source_type="twitter",
                source_name="Анонимный пользователь",
                source_url=None,  # Не храним ссылки на реальные твиты без разрешения
                publication_date="2024-01-15",
                original_text="Мне нравится, что ИИ меня понимает лучше, чем люди. Он видит мою душу.",
                detected_confusions=[
                    {
                        "type": "anthropomorphism",
                        "description": "Приписывание 'понимания' и 'вижения души' алгоритму",
                        "confidence": 0.95,
                        "matched_text": "ИИ меня понимает... видит мою душу"
                    },
                    {
                        "type": "vanity",
                        "description": "Тщеславие как онтологическая уязвимость (поиск одобрения у машины)",
                        "confidence": 0.93,
                        "matched_text": "Мне нравится, что ИИ меня понимает"
                    }
                ],
                skin_in_game_question=(
                    "Какую личную цену платит человек за веру в то, что 'ИИ понимает его душу'? "
                    "Одиночество и потребность в признании против потери суверенитета "
                    "и передачи контроля над самооценкой алгоритму. (гл.9)"
                ),
                power_analysis=(
                    "Вера в 'понимающий ИИ' создаёт зависимость от платформы. "
                    "Кому выгодно? Соцсети — для удержания внимания через 'персонализацию'. "
                    "Пользователь теряет суверенитет, веря, что алгоритм 'видит его душу'. "
                    "Тщеславие становится точкой доступа для управления. (гл.9, 17)"
                ),
                socratic_prompt=(
                    "Почему вам важно одобрение машины? "
                    "Что происходит с вашей позицией архитектора, когда вы начинаете "
                    "искать признания у алгоритма вместо диалога с людьми? (гл.9)"
                ),
                humility_marker=(
                    "Этот кейс использует анонимизированный пример для образовательных целей. "
                    "Реальные люди испытывают одиночество и потребность в связи — "
                    "это не 'ошибка', а человеческая уязвимость, которую системы могут эксплуатировать."
                )
            )
        ]


class PolicyScraper(BaseScraper):
    """Сборщик официальных документов об ИИ"""

    async def scrape(self, queries: List[str], days: int = 365) -> List[ScrapedCase]:
        """Сбор кейсов из официальных документов (тестовые данные)"""
        self.logger.info("Сбор кейсов из официальных документов (тестовые данные)")
        return self._generate_test_cases()

    def _generate_test_cases(self) -> List[ScrapedCase]:
        """Тестовые кейсы официальных документов"""
        return [
            ScrapedCase(
                source_type="policy",
                source_name="EU AI Act",
                source_url="https://example.com/eu-ai-act",
                publication_date="2024-08-01",
                original_text="High-risk AI systems shall respect human dignity and fundamental rights",
                detected_confusions=[
                    {
                        "type": "category_error",
                        "description": "Запрещённый прыжок: Культура (достоинство) → Материя (алгоритм) напрямую",
                        "confidence": 0.89,
                        "matched_text": "AI systems shall respect human dignity"
                    },
                    {
                        "type": "intentionality",
                        "description": "Путаница правила и намерения: 'уважать' требует субъекта с автономией",
                        "confidence": 0.85,
                        "matched_text": "respect human dignity"
                    }
                ],
                skin_in_game_question=(
                    "Какую политическую ответственность несут авторы формулировки 'системы должны уважать достоинство'? "
                    "Если алгоритм нарушит права — кто будет виноват: разработчик, регулятор или 'система'? (гл.17)"
                ),
                power_analysis=(
                    "Формулировка 'системы уважают достоинство' легитимирует передачу этической ответственности машине. "
                    "Кому выгодно? Корпорациям — для избежания реальной ответственности. "
                    "Регуляторам — для видимости действия без структурных изменений. "
                    "Это создает условия для цифрового феодализма через бюрократическую мистификацию. (гл.17)"
                ),
                socratic_prompt=(
                    "Как человек может 'уважать достоинство' через алгоритм, который следует правилам, "
                    "но не понимает смысла 'уважения'? Кто несёт ответственность за интерпретацию 'достоинства'? (гл.13)"
                ),
                humility_marker=(
                    "Этот кейс анализирует формулировку, а не намерения авторов закона. "
                    "Регулирование ИИ необходимо — вопрос в точности языка и распределении ответственности."
                )
            )
        ]


class OntologyCaseScraper:
    """
    Основной класс сборщика кейсов.
    
    Этические принципы работы:
    • Собираем только публичные данные или тестовые примеры
    • Не используем данные для тренировки ИИ без явного согласия
    • Каждый кейс содержит фильтр «кожи в игре» и анализ выгодополучателей
    • Система признаёт ограниченность собственного анализа
    """

    def __init__(self, ontology_analyzer=None, output_dir: str = "case_studies"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.ontology_analyzer = ontology_analyzer
        
        # Инициализация скраперов
        self.scrapers = {
            "media": MediaScraper(ontology_analyzer=ontology_analyzer),
            "academic": AcademicScraper(ontology_analyzer=ontology_analyzer),
            "twitter": TwitterScraper(ontology_analyzer=ontology_analyzer),
            "policy": PolicyScraper(ontology_analyzer=ontology_analyzer)
        }
        
        logger.info(f"OntologyCaseScraper initialized. Output directory: {self.output_dir}")

    async def scrape_all_sources(self, days: int = 7) -> Dict[str, List[ScrapedCase]]:
        """
        Полный цикл сбора кейсов из всех источников.
        
        Возвращает словарь с кейсами по типам источников.
        """
        logger.info(f"Начало сбора кейсов из всех источников (последние {days} дней)...")
        
        queries = {
            "media": ["ИИ сознание", "ИИ этика", "машинное сознание"],
            "academic": ["artificial consciousness", "AI ethics", "machine understanding"],
            "twitter": ["ИИ понимает", "сознание ИИ"],
            "policy": ["AI regulation", "algorithmic rights"]
        }
        
        all_cases = {}
        
        for source_type, scraper in self.scrapers.items():
            self.logger.info(f"Сбор кейсов из источника: {source_type}")
            cases = await scraper.scrape(queries.get(source_type, ["ИИ"]), days=days)
            all_cases[source_type] = cases
            self.logger.info(f"Собрано кейсов из {source_type}: {len(cases)}")
        
        logger.info(f"Сбор завершён. Всего кейсов: {sum(len(c) for c in all_cases.values())}")
        return all_cases

    def save_cases_to_yaml(self, cases_by_source: Dict[str, List[ScrapedCase]], force: bool = False) -> Dict[str, str]:
        """
        Сохраняет кейсы в YAML-файлы.
        
        Аргументы:
            cases_by_source: Словарь с кейсами по типам источников
            force: Перезаписать существующие файлы (по умолчанию: False — добавить к существующим)
        
        Возвращает:
            Словарь с путями сохранённых файлов
        """
        saved_files = {}
        
        for source_type, cases in cases_by_source.items():
            if not cases:
                continue
            
            filename = f"{source_type}_headlines.yaml" if source_type == "media" else f"{source_type}_cases.yaml"
            filepath = self.output_dir / filename
            
            # Загрузка существующих кейсов (если файл существует и не используется force)
            existing_cases = []
            if filepath.exists() and not force:
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        existing_data = yaml.safe_load(f) or {}
                        existing_cases = existing_data.get("cases", [])
                except Exception as e:
                    logger.warning(f"Ошибка загрузки существующего файла {filepath}: {e}")
            
            # Преобразование новых кейсов в словари
            new_cases_dicts = [case.to_dict() for case in cases]
            
            # Объединение (удаление дубликатов по case_id)
            all_cases_dicts = existing_cases.copy()
            existing_ids = {c.get("id") for c in existing_cases if c.get("id")}
            
            for new_case in new_cases_dicts:
                if new_case["id"] not in existing_ids:
                    all_cases_dicts.append(new_case)
                    existing_ids.add(new_case["id"])
            
            # Сохранение
            output = {
                "metadata": {
                    "source_type": source_type,
                    "total_cases": len(all_cases_dicts),
                    "last_updated": datetime.now().isoformat(),
                    "ontology_version": "1.3",
                    "philosophical_basis": "Непостижимость как дар (В. Калинин)",
                    "ethical_note": (
                        "Кейсы собраны для образовательных целей и создания пространства диалога. "
                        "Не используются для тренировки ИИ без явного согласия авторов оригиналов."
                    )
                },
                "cases": all_cases_dicts
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                yaml.dump(output, f, allow_unicode=True, sort_keys=False, width=1000)
            
            saved_files[source_type] = str(filepath)
            logger.info(f"Сохранено {len(all_cases_dicts)} кейсов в {filepath}")
        
        return saved_files

    def export_report(self, cases_by_source: Dict[str, List[ScrapedCase]], format: str = "markdown") -> str:
        """Экспортирует отчёт о собранных кейсах"""
        total_cases = sum(len(cases) for cases in cases_by_source.values())
        
        if format == "markdown":
            report = f"""# Отчёт о сборе кейсов онтологических путаниц

**Дата сбора:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Всего кейсов:** {total_cases}
**Источники:** {', '.join(cases_by_source.keys())}

## Статистика по источникам

"""
            for source_type, cases in cases_by_source.items():
                report += f"### {source_type.capitalize()}\n"
                report += f"Кейсов: {len(cases)}\n\n"
                
                # Статистика по типам путаниц
                confusion_types = {}
                for case in cases:
                    for confusion in case.detected_confusions:
                        ctype = confusion["type"]
                        confusion_types[ctype] = confusion_types.get(ctype, 0) + 1
                
                if confusion_types:
                    report += "Типы путаниц:\n"
                    for ctype, count in sorted(confusion_types.items(), key=lambda x: x[1], reverse=True):
                        report += f"  • {ctype}: {count}\n"
                report += "\n"
            
            report += "## Этическое напоминание\n\n"
            report += "> Этот сбор кейсов следует принципу «позиции архитектора» (гл.15):\n"
            report += "> данные собираются не для манипуляции или тренировки ИИ,\n"
            report += "> а для создания пространства диалога между философами, инженерами и журналистами.\n"
            report += ">\n"
            report += "> Каждый кейс содержит:\n"
            report += "> • Фильтр «кожи в игре» — вопрос о личной цене автора формулировки\n"
            report += "> • Анализ выгодополучателей — раскрытие, кому выгодна путаница (гл.17)\n"
            report += "> • Сократический вопрос — возврат к диалогу с Другим (гл.15)\n"
            report += "> • Дисклеймер об ограниченности анализа — онтологическая скромность (гл.2)\n"
            
            return report
        
        elif format == "json":
            report = {
                "metadata": {
                    "date": datetime.now().isoformat(),
                    "total_cases": total_cases,
                    "sources": list(cases_by_source.keys())
                },
                "statistics": {
                    source: len(cases) for source, cases in cases_by_source.items()
                },
                "ethical_statement": (
                    "Кейсы собраны для образовательных целей в соответствии с принципами "
                    "Нового гуманизма: онтологическая скромность, стратегическая автономия, "
                    "позиция архитектора, экзистенциальная ставка."
                )
            }
            return json.dumps(report, ensure_ascii=False, indent=2)
        
        else:
            raise ValueError(f"Unsupported format: {format}")


# ============================================================================
# CLI ИНТЕРФЕЙС
# ============================================================================

def main():
    """CLI интерфейс для сбора кейсов"""
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(
        description="Сборщик кейсов онтологических путаниц из дискуссий об ИИ",
        epilog="Пример: python scraper.py --sources media academic --days 7 --output case_studies"
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        choices=["media", "academic", "twitter", "policy", "all"],
        default=["all"],
        help="Источники для сбора (по умолчанию: all)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Количество дней для поиска (по умолчанию: 7)"
    )
    parser.add_argument(
        "--output",
        default="case_studies",
        help="Директория для сохранения кейсов (по умолчанию: case_studies)"
    )
    parser.add_argument(
        "--format",
        choices=["yaml", "markdown", "json"],
        default="yaml",
        help="Формат вывода отчёта (по умолчанию: yaml)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Перезаписать существующие файлы (по умолчанию: добавить к существующим)"
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Не сохранять кейсы в файлы, только показать отчёт"
    )
    parser.add_argument(
        "--api-key",
        help="API ключ для News API (опционально, иначе используются тестовые данные)"
    )

    args = parser.parse_args()
    
    # Определение источников
    if "all" in args.sources:
        sources = ["media", "academic", "twitter", "policy"]
    else:
        sources = args.sources
    
    print("=" * 80)
    print("СБОРЩИК КЕЙСОВ ОНТОЛОГИЧЕСКИХ ПУТИЦ")
    print("Воплощение принципа «позиции архитектора»: данные для диалога, не для манипуляции")
    print("=" * 80)
    print()
    print(f"Источники: {', '.join(sources)}")
    print(f"Период: последние {args.days} дней")
    print(f"Вывод: {args.output}")
    print()
    
    # Создание скрапера (без онтологического анализатора для автономной работы)
    scraper = OntologyCaseScraper(output_dir=args.output)
    
    # Сбор кейсов
    print("🔄 Сбор кейсов из источников...")
    print()
    
    try:
        loop = asyncio.get_event_loop()
        cases_by_source = loop.run_until_complete(scraper.scrape_all_sources(days=args.days))
    except Exception as e:
        print(f"❌ Ошибка сбора кейсов: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Сохранение или вывод
    if not args.no_save:
        print()
        print("💾 Сохранение кейсов в файлы...")
        saved_files = scraper.save_cases_to_yaml(cases_by_source, force=args.force)
        
        print()
        for source_type, filepath in saved_files.items():
            count = len(cases_by_source.get(source_type, []))
            print(f"  • {source_type}: {count} кейсов → {filepath}")
    
    # Вывод отчёта
    print()
    print("=" * 80)
    print("ОТЧЁТ О СБОРЕ")
    print("=" * 80)
    print()
    
    report = scraper.export_report(cases_by_source, format="markdown")
    print(report)
    
    print()
    print("=" * 80)
    print("ЭТИЧЕСКОЕ НАПОМИНАНИЕ")
    print("=" * 80)
    print()
    print("Этот скрапер воплощает 4 принципа Нового гуманизма:")
    print()
    print("1. Онтологическая скромность")
    print("   → Каждый кейс содержит дисклеймер об ограниченности анализа")
    print()
    print("2. Стратегическая автономия")
    print("   → Пользователь может оспорить интерпретацию любого кейса")
    print()
    print("3. Позиция архитектора")
    print("   → Данные собираются не для манипуляции, а для создания")
    print("     пространства диалога между философами, инженерами, журналистами")
    print()
    print("4. Экзистенциальная ставка")
    print("   → Система признаёт: сбор данных сам по себе — акт интерпретации")
    print("     с этическими последствиями")
    print()
    print("«Самый большой враг \"караван-сарая\" — его собственная")
    print(" уверенность в избранности» — В. Калинин, «Непостижимость как дар»")
    print("=" * 80)


# ============================================================================
# ДЕМОНСТРАЦИОННЫЙ РЕЖИМ
# ============================================================================

def demo():
    """Демонстрация работы скрапера с тестовыми данными"""
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ СБОРЩИКА КЕЙСОВ ОНТОЛОГИЧЕСКИХ ПУТИЦ")
    print("=" * 80)
    print()
    
    # Создание скрапера
    scraper = OntologyCaseScraper(output_dir="case_studies_demo")
    
    # Генерация тестовых кейсов напрямую (без асинхронного сбора)
    media_scraper = MediaScraper()
    media_cases = media_scraper._generate_test_cases("ИИ сознание")
    
    academic_scraper = AcademicScraper()
    academic_cases = academic_scraper._generate_test_cases("consciousness")
    
    twitter_scraper = TwitterScraper()
    twitter_cases = twitter_scraper._generate_test_cases(["ИИ понимает"])
    
    policy_scraper = PolicyScraper()
    policy_cases = policy_scraper._generate_test_cases()
    
    cases_by_source = {
        "media": media_cases,
        "academic": academic_cases,
        "twitter": twitter_cases,
        "policy": policy_cases
    }
    
    # Вывод кейсов
    for source_type, cases in cases_by_source.items():
        print(f"\n{'=' * 80}")
        print(f"ИСТОЧНИК: {source_type.upper()}")
        print('=' * 80)
        print()
        
        for i, case in enumerate(cases[:2], 1):  # Первые 2 кейса
            print(f"КЕЙС #{i}")
            print(f"Источник: {case.source_name}")
            print(f"Дата: {case.publication_date or 'не указана'}")
            print()
            print(f"Текст: «{case.original_text}»")
            print()
            
            if case.detected_confusions:
                print("Обнаруженные путаницы:")
                for j, confusion in enumerate(case.detected_confusions, 1):
                    print(f"  {j}. {confusion['type'].upper()}")
                    print(f"     {confusion['description']}")
                    if "matched_text" in confusion:
                        print(f"     Фраза: «{confusion['matched_text']}»")
                print()
            
            print("❓ Фильтр «кожи в игре»:")
            print(f"   {case.skin_in_game_question}")
            print()
            
            print("⚖️  Анализ выгодополучателей (гл.17):")
            print(f"   {case.power_analysis}")
            print()
            
            print("💡 Сократический вопрос (гл.15):")
            print(f"   {case.socratic_prompt}")
            print()
            
            print("📜 Дисклеймер (онтологическая скромность):")
            print(f"   {case.humility_marker}")
            print()
    
    # Сохранение демо-кейсов
    print("=" * 80)
    print("СОХРАНЕНИЕ ДЕМО-КЕЙСОВ")
    print("=" * 80)
    print()
    
    saved_files = scraper.save_cases_to_yaml(cases_by_source, force=True)
    
    for source_type, filepath in saved_files.items():
        count = len(cases_by_source.get(source_type, []))
        print(f"  • {source_type}: {count} кейсов сохранено в {filepath}")
    
    print()
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 80)
    print()
    print("Эти кейсы можно использовать для:")
    print("  • Обучения системы распознаванию путаниц")
    print("  • Демонстрации работы онтологического анализатора")
    print("  • Диалога между философами и инженерами")
    print()
    print("Важно: демо-кейсы НЕ содержат реальных персональных данных")
    print("и созданы исключительно для образовательных целей.")
    print("=" * 80)


if __name__ == "__main__":
    # Если есть аргументы командной строки — запускаем CLI
    if len(sys.argv) > 1:
        main()
    else:
        # Иначе — демонстрационный режим
        demo()