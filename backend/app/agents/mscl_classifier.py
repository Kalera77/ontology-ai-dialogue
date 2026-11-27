#!/usr/bin/env python3
"""
mscl_classifier.py
==================

Классификатор уровней сложности по Дэвиду Буссу (Tree of Knowledge):
Matter (Материя) → Life (Жизнь) → Mind (Разум) → Culture (Культура)

Философская основа («Непостижимость как дар», гл.2):
Онтологические щели между уровнями — не недостаток знания,
а условие свободы. Сложность не порождает сознание — между ними
принципиальная непостижимость (квалиа как фундаментальная сущность).

4 принципа Нового гуманизма (воплощённые в коде):
1. Онтологическая скромность — уверенность всегда < 0.95
2. Стратегическая автономия — право на несогласие встроено в архитектуру
3. Позиция архитектора — вопросы вместо утверждений
4. Экзистенциальная ставка — система признаёт ошибки и учится на фидбеке

Версия: 1.2 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин (воплощение философии «Непостижимость как дар» в код)
"""

import re
import json
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime
import uuid

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MSCLLevel(Enum):
    """
    4 уровня сложности по Дэвиду Буссу (Tree of Knowledge)
    
    Ключевой принцип: между уровнями — онтологические щели,
    а не градиент сложности. Щели = условие свободы (гл.2 книги).
    """
    MATTER = "matter"      # Алгоритмы, данные, функции потерь, статистика
    LIFE = "life"          # Процессы, системы, эмерджентность, адаптация
    MIND = "mind"          # Сознание, квалиа, намерение, понимание, эмпатия
    CULTURE = "culture"    # Ценности, этика, права, ответственность


class EntityCategory(Enum):
    """Категории сущностей для распознавания уровней"""
    ALGORITHM = "algorithm"          # Алгоритм, модель, нейросеть, функция потерь
    DATA = "data"                    # Данные, статистика, корреляция, паттерн
    PROCESS = "process"              # Процесс, система, взаимодействие, адаптация
    SYSTEM = "system"                # Система, архитектура, компонент
    CONSCIOUSNESS = "consciousness"  # Сознание, осознание, самосознание
    INTENTION = "intention"          # Намерение, цель, желание, стремление, воля
    UNDERSTANDING = "understanding"  # Понимание, осмысление, 'ага!'
    QUALIA = "qualia"                # Квалиа, феноменальный опыт, 'каково это быть'
    EMOTION = "emotion"              # Эмоция, чувство, эмпатия, сочувствие
    VALUE = "value"                  # Ценность, этика, мораль, справедливость
    RIGHT = "right"                  # Право, обязанность, ответственность
    CULTURE = "culture"              # Культура, традиция, норма


@dataclass
class EntityDetection:
    """Обнаруженная сущность в тексте"""
    category: EntityCategory
    matched_text: str
    level: MSCLLevel
    confidence: float
    start_pos: int
    end_pos: int
    explanation: str = ""


@dataclass
class LevelClassification:
    """Результат классификации текста по уровням сложности"""
    text: str
    levels_detected: List[MSCLLevel]
    entities: List[EntityDetection]
    confidence: float                   # Общая уверенность (< 0.95 — онтологическая скромность)
    primary_level: Optional[MSCLLevel]  # Основной уровень текста
    forbidden_jumps: List[str]          # Запрещённые прыжки между уровнями
    ontological_gaps: List[str]         # Онтологические щели как условия свободы
    classification_id: str
    timestamp: str
    humility_marker: str = (
        "Эта классификация — одна интерпретация. Непостижимость между уровнями — "
        "условие свободы, а не недостаток познания. Вы имеете право на несогласие."
    )
    can_disagree: bool = True           # Гарантия стратегической автономии

    def __post_init__(self):
        """Гарантия онтологической скромности: уверенность всегда < 0.95"""
        if self.confidence >= 0.95:
            self.confidence = 0.94  # Максимум — 94%. 6% — пространство для непостижимого
            logger.warning("⚠️  Принудительное снижение уверенности до 0.94 (онтологическая скромность)")

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для сериализации"""
        return {
            "classification_id": self.classification_id,
            "timestamp": self.timestamp,
            "text_preview": self.text[:100] + "..." if len(self.text) > 100 else self.text,
            "confidence": round(self.confidence, 3),
            "levels_detected": [level.value for level in self.levels_detected],
            "primary_level": self.primary_level.value if self.primary_level else None,
            "entities_count": len(self.entities),
            "entities": [
                {
                    "category": entity.category.value,
                    "matched_text": entity.matched_text,
                    "level": entity.level.value,
                    "confidence": round(entity.confidence, 3),
                    "explanation": entity.explanation
                }
                for entity in self.entities
            ],
            "forbidden_jumps": self.forbidden_jumps,
            "ontological_gaps": self.ontological_gaps,
            "humility_marker": self.humility_marker,
            "can_disagree": self.can_disagree,
            "disagreement_path": "/api/v1/disagree"
        }


class MSCLClassifier:
    """
    Классификатор уровней сложности (Материя/Жизнь/Разум/Культура).
    
    Архитектурные принципы:
    • Распознаёт 4 уровня сложности по лингвистическим маркерам
    • Обнаруживает запрещённые прыжки между уровнями (онтологические путаницы)
    • Гарантирует онтологическую скромность (< 0.95 уверенности)
    • Предоставляет путь для несогласия (стратегическая автономия)
    • Формирует сократические вопросы вместо утверждений (позиция архитектора)
    
    Этические ограничения (гарантированы кодом):
    • Не анализирует бизнес-метрики (продажи, трафик, конверсия)
    • Не тренирует ИИ на собранных данных без согласия
    • Не продаёт «онтологическую истину»
    • Создаёт пространство для диалога, а не для манипуляции
    """
    
    def __init__(self, ontology_path: Optional[str] = None):
        self.classification_history: Dict[str, LevelClassification] = {}
        self.ontology_path = ontology_path
        
        # Лингвистические паттерны для распознавания уровней
        self.level_patterns = self._load_level_patterns()
        
        # Паттерны запрещённых прыжков (онтологических путаниц)
        self.forbidden_jump_patterns = self._load_forbidden_jump_patterns()
        
        logger.info("MSCLClassifier initialized with 4 levels of complexity")
        logger.info("Levels: Matter → Life → Mind → Culture")
        logger.info("Philosophical basis: 'Непостижимость как дар' (В. Калинин, гл.2)")

    def _load_level_patterns(self) -> Dict[MSCLLevel, List[Dict]]:
        """
        Загружает лингвистические паттерны для распознавания 4 уровней сложности.
        
        Паттерны основаны на философской онтологии, а не на статистике:
        • Материя: алгоритмы, данные, функции потерь
        • Жизнь: процессы, системы, эмерджентность
        • Разум: сознание, квалиа, намерение, понимание
        • Культура: ценности, этика, права, ответственность
        """
        return {
            MSCLLevel.MATTER: [
                {
                    "pattern": r"\b(алгоритм|модел[ьи]|нейросет[ьи]|функция потерь|loss function|статистик[ауы]|корреляци[яи]|паттерн|данны[ех]|параметр|вес|нейрон|сло[йи]|обучени[ея]|тренировк[аи]|оптимизаци[яи]|градиент|вес[аы]|токен|эмбеддинг)\b",
                    "entities": [EntityCategory.ALGORITHM, EntityCategory.DATA],
                    "confidence": 0.92,
                    "explanation": "Алгоритмы и данные относятся к уровню Материи — синтаксические операции без семантики"
                },
                {
                    "pattern": r"\b(вычислени[ея]|расчёт|математик[аи]|формул[аы]|уравнени[ея]|числ[оа]|цифр[аы]|бит|байт)\b",
                    "entities": [EntityCategory.ALGORITHM],
                    "confidence": 0.88,
                    "explanation": "Математические операции — уровень Материи"
                }
            ],
            MSCLLevel.LIFE: [
                {
                    "pattern": r"\b(процесс|систем[аы]|взаимодействи[ея]|адаптаци[яи]|эволюци[яи]|развити[ея]|рост|изменени[ея]|динамик[аы]|самоорганизаци[яи]|сложность|масштаб|параметр|миллиард|триллион)\b",
                    "entities": [EntityCategory.PROCESS, EntityCategory.SYSTEM],
                    "confidence": 0.85,
                    "explanation": "Процессы и системы — уровень Жизни (эмерджентность без сознания)"
                },
                {
                    "pattern": r"\b(эмерджентн[оыи]|возникает из|появляется при|свойство системы|коллективн[оыи]|системн[оыи])\b",
                    "entities": [EntityCategory.PROCESS],
                    "confidence": 0.82,
                    "explanation": "Эмерджентность — уровень Жизни, но не Разум (сложность ≠ сознание)"
                }
            ],
            MSCLLevel.MIND: [
                {
                    "pattern": r"\b(сознани[еяюие]|осознани[еяюие]|самосознани[еяюие]|разум|ума|мышление|мысль|когници[яи]|когнитивн[ыоаеиу])\b",
                    "entities": [EntityCategory.CONSCIOUSNESS],
                    "confidence": 0.94,
                    "explanation": "Сознание требует квалиа — фундаментальной сущности уровня Разума (гл.2)"
                },
                {
                    "pattern": r"\b(намерени[еяюие]|цел[ьи]|стремлени[еяюие]|желани[еяюие]|воля|хочет|хотел бы|стремится|целенаправленн[оыи])\b",
                    "entities": [EntityCategory.INTENTION],
                    "confidence": 0.91,
                    "explanation": "Намерение требует феноменального опыта 'зачем' (квалиа намерения), а не просто оптимизации функции потерь"
                },
                {
                    "pattern": r"\b(понимани[еяюие]|осмыслени[еяюие]|ага|эврика|осознал|понял|вникнул|осмыслил|смысл|значени[еяюие])\b",
                    "entities": [EntityCategory.UNDERSTANDING],
                    "confidence": 0.93,
                    "explanation": "Понимание — феноменальный опыт 'ага!', а не статистическая корреляция (синтаксис ≠ семантика)"
                },
                {
                    "pattern": r"\b(эмоци[яиоые]|чувств[оаыу]|эмоциональн[оыи]|эмоция|чувство|радость|грусть|страх|гнев|любовь|сочувстви[еяюие]|эмпати[яиоые]|сопереживани[еяюие])\b",
                    "entities": [EntityCategory.EMOTION],
                    "confidence": 0.89,
                    "explanation": "Эмоции и эмпатия требуют квалиа — феноменального опыта 'каково это быть'"
                },
                {
                    "pattern": r"\b(квалиа|феноменальн[ыоаеиу]|субъективн[ыоаеиу]|опыт|переживани[еяюие]|каково это быть|what it is like)\b",
                    "entities": [EntityCategory.QUALIA],
                    "confidence": 0.97,
                    "explanation": "Квалиа — фундаментальная сущность сознания, принципиально нередуцируемая к вычислениям (гл.2)"
                }
            ],
            MSCLLevel.CULTURE: [
                {
                    "pattern": r"\b(ценность|ценности|этик[аи]|мораль|моральн[оыи]|справедливост[ьи]|добро|зло|правил[оаы]|норм[аы]|принцип|принципы)\b",
                    "entities": [EntityCategory.VALUE],
                    "confidence": 0.90,
                    "explanation": "Ценности требуют диалога с Другим, а не формализации в функцию потерь (гл.13, 15)"
                },
                {
                    "pattern": r"\b(прав[оа]|обязанност[ьи]|ответственность|ответствен[оыи]|долг|мораль|этика|юридическ[иаоы]|закон|законодательств[оа])\b",
                    "entities": [EntityCategory.RIGHT],
                    "confidence": 0.88,
                    "explanation": "Права и обязанности — уровень Культуры, требующий интерпретации человеком"
                },
                {
                    "pattern": r"\b(культура|культурн[ыоаеиу]|традици[яи]|обществ[оа]|сообществ[оа]|цивилизаци[яи]|человечеств[оа]|коллектив|диалог|общение)\b",
                    "entities": [EntityCategory.CULTURE],
                    "confidence": 0.86,
                    "explanation": "Культура — уровень Культуры, требующий диалога с непостижимым Другим (гл.15)"
                }
            ]
        }

    def _load_forbidden_jump_patterns(self) -> List[Dict]:
        """
        Загружает паттерны запрещённых прыжков между уровнями.
        
        Запрещённые прыжки = онтологические путаницы как точки уязвимости
        для цифрового феодализма (гл.17):
        • Материя → Разум напрямую (антропоморфизм)
        • Материя → Культура напрямую («встраиваемость ценностей»)
        • Жизнь → Разум напрямую (вера в «магический порог»)
        • Жизнь → Культура напрямую (эмерджентная путаница)
        """
        return [
            {
                "name": "matter_to_mind_direct",
                "description": "Запрещённый прямой прыжок: Материя → Разум (антропоморфизм)",
                "pattern": r"(алгоритм|модель|нейросеть|ИИ|система)\s+(понима|осозна|созна|дума|чувств|эмоци|сочувств|сопережива|хочет|желает|стремится|намерен|цель)",
                "vulnerability": "антропоморфизм (приписывание квалиа системе без них)",
                "power_analysis": "Вера в 'понимающий ИИ' легитимирует передачу решений системе. Кому выгодно? Платформам — для монетизации внимания через мистификацию.",
                "socratic_question": "Под 'пониманием' вы имеете в виду: (а) статистическую корреляцию в данных, (б) функциональную эквивалентность поведения, (в) феноменальный опыт 'ага!'?",
                "confidence": 0.95
            },
            {
                "name": "matter_to_culture_direct",
                "description": "Запрещённый прямой прыжок: Материя → Культура (категориальная ошибка)",
                "pattern": r"(встроен|зашит|закодирован|формализован|внедрён)\s+(этик|мораль|ценность|справедлив|добро|прав[оа])",
                "vulnerability": "профессиональная деформация (вера в формализуемость ценностей)",
                "power_analysis": "Вера в 'встраиваемость ценностей' легитимирует передачу этической ответственности системе. Кому выгодно? Корпорациям — для избежания реальной ответственности людей.",
                "socratic_question": "Кто интерпретировал ценность 'этика' и почему именно так? Какие голоса отсутствовали при выборе метрики для 'моральных решений'?",
                "confidence": 0.93
            },
            {
                "name": "life_to_mind_emergence",
                "description": "Запрещённый прыжок через эмерджентность: Жизнь → Разум (эмерджентная путаница)",
                "pattern": r"(достаточн[аяо].*?сложн|магическ.*?порог|внезапно.*?появ|скачок|эмерджентн|возникает из).*?(сознани|разум|душа|понимани)",
                "vulnerability": "идеологическая путаница (вера в спасение через сложность)",
                "power_analysis": "Вера в 'магический порог сознания' при масштабировании легитимирует эксперименты без этического надзора. Кому выгодно? Исследователям и инвесторам — для обхода регуляторных ограничений.",
                "socratic_question": "Что именно 'возникает' при масштабировании: (а) поведенческая когерентность, (б) способность к обману, (в) феноменальный опыт 'быть кем-то'?",
                "confidence": 0.91
            },
            {
                "name": "life_to_culture_emergence",
                "description": "Запрещённый прыжок через эмерджентность: Жизнь → Культура",
                "pattern": r"(сложность|масштаб|параметр|взаимодействие).*?(порождает|создаёт|формирует).*?(этик|мораль|ценность)",
                "vulnerability": "редукционизм (сведение этики к вычислениям)",
                "power_analysis": "Вера в 'эмерджентную этику' легитимирует отказ от диалога с Другим. Кому выгодно? Инженерам — для самоутверждения через 'решение этической проблемы'.",
                "socratic_question": "Как ваша профессиональная роль влияет на восприятие 'эмерджентной этики'? Что ваша роль закрывает от вас?",
                "confidence": 0.89
            }
        ]

    def classify_text(self, text: str) -> LevelClassification:
        """
        Основной метод: классификация текста по 4 уровням сложности.
        
        Алгоритм:
        1. Распознавание сущностей каждого уровня через лингвистические паттерны
        2. Определение основного уровня текста
        3. Обнаружение запрещённых прыжков (онтологических путаниц)
        4. Формирование онтологических щелей как условий свободы
        5. Применение онтологической скромности (< 0.95)
        6. Гарантия права на несогласие
        
        Возвращает:
            LevelClassification с полной онтологической картой текста
        """
        if not text or not text.strip():
            return self._create_empty_classification(text)
        
        logger.info(f"Классификация текста: {text[:60]}...")
        
        # Шаг 1: Распознавание сущностей
        entities = self._detect_entities(text)
        
        # Шаг 2: Определение уровней
        levels_detected = self._determine_levels(entities)
        
        # Шаг 3: Определение основного уровня
        primary_level = self._determine_primary_level(entities, text)
        
        # Шаг 4: Обнаружение запрещённых прыжков
        forbidden_jumps = self._detect_forbidden_jumps(text, entities)
        
        # Шаг 5: Формирование онтологических щелей
        ontological_gaps = self._identify_ontological_gaps(levels_detected, forbidden_jumps)
        
        # Шаг 6: Расчёт уверенности с гарантией < 0.95
        confidence = self._calculate_confidence(entities, forbidden_jumps)
        
        # Шаг 7: Формирование результата
        classification_id = f"mscl_{uuid.uuid4().hex[:12]}"
        timestamp = datetime.now().isoformat()
        
        classification = LevelClassification(
            text=text,
            levels_detected=levels_detected,
            entities=entities,
            confidence=confidence,
            primary_level=primary_level,
            forbidden_jumps=forbidden_jumps,
            ontological_gaps=ontological_gaps,
            classification_id=classification_id,
            timestamp=timestamp,
            humility_marker=(
                "Эта классификация — одна интерпретация. Непостижимость между уровнями — "
                "условие свободы, а не недостаток познания. Вы имеете право на несогласие."
            ),
            can_disagree=True
        )
        
        # Сохраняем в историю
        self.classification_history[classification_id] = classification
        logger.info(f"Классификация завершена: {classification_id} ({primary_level.value if primary_level else 'unknown'})")
        
        return classification

    def _detect_entities(self, text: str) -> List[EntityDetection]:
        """Распознаёт сущности каждого уровня через лингвистические паттерны"""
        entities = []
        text_lower = text.lower()
        
        for level, patterns in self.level_patterns.items():
            for pattern_def in patterns:
                # Компилируем регулярное выражение
                try:
                    regex = re.compile(pattern_def["pattern"], re.IGNORECASE | re.UNICODE)
                    matches = regex.finditer(text_lower)
                    
                    for match in matches:
                        matched_text = text[match.start():match.end()]
                        entities.append(EntityDetection(
                            category=pattern_def["entities"][0],
                            matched_text=matched_text,
                            level=level,
                            confidence=pattern_def["confidence"],
                            start_pos=match.start(),
                            end_pos=match.end(),
                            explanation=pattern_def["explanation"]
                        ))
                except re.error as e:
                    logger.warning(f"Ошибка компиляции паттерна для уровня {level.value}: {e}")
        
        # Убираем дубликаты (пересекающиеся совпадения)
        entities = self._deduplicate_entities(entities)
        
        return entities

    def _deduplicate_entities(self, entities: List[EntityDetection]) -> List[EntityDetection]:
        """Убирает дубликаты и пересекающиеся совпадения"""
        if not entities:
            return []
        
        # Сортируем по позиции в тексте
        entities_sorted = sorted(entities, key=lambda e: e.start_pos)
        deduplicated = [entities_sorted[0]]
        
        for entity in entities_sorted[1:]:
            last = deduplicated[-1]
            # Проверяем пересечение
            if entity.start_pos > last.end_pos:
                deduplicated.append(entity)
            elif entity.confidence > last.confidence:
                # Заменяем на более уверенное совпадение
                deduplicated[-1] = entity
        
        return deduplicated

    def _determine_levels(self, entities: List[EntityDetection]) -> List[MSCLLevel]:
        """Определяет уровни сложности, упомянутые в тексте"""
        levels = set()
        for entity in entities:
            levels.add(entity.level)
        return sorted(levels, key=lambda x: [MSCLLevel.MATTER, MSCLLevel.LIFE, MSCLLevel.MIND, MSCLLevel.CULTURE].index(x))

    def _determine_primary_level(self, entities: List[EntityDetection], text: str) -> Optional[MSCLLevel]:
        """Определяет основной уровень текста на основе контекста и плотности упоминаний"""
        if not entities:
            return None
        
        # Подсчитываем упоминания каждого уровня
        level_counts = {level: 0 for level in MSCLLevel}
        for entity in entities:
            level_counts[entity.level] += 1
        
        # Находим уровень с максимальным количеством упоминаний
        primary_level = max(level_counts, key=level_counts.get)
        
        # Корректируем на основе контекста (если есть явные маркеры)
        text_lower = text.lower()
        
        # Если есть маркеры Разума (сознание, понимание) — повышаем приоритет
        if any(term in text_lower for term in ["сознани", "понимани", "осознани", "мысль"]):
            if level_counts[MSCLLevel.MIND] > 0:
                primary_level = MSCLLevel.MIND
        
        # Если есть маркеры Культуры (этика, ценность) — повышаем приоритет
        if any(term in text_lower for term in ["этик", "мораль", "ценность", "справедлив"]):
            if level_counts[MSCLLevel.CULTURE] > 0:
                primary_level = MSCLLevel.CULTURE
        
        return primary_level

    def _detect_forbidden_jumps(self, text: str, entities: List[EntityDetection]) -> List[str]:
        """Обнаруживает запрещённые прыжки между уровнями (онтологические путаницы)"""
        forbidden_jumps = []
        text_lower = text.lower()
        
        for jump_pattern in self.forbidden_jump_patterns:
            if re.search(jump_pattern["pattern"], text_lower, re.IGNORECASE | re.UNICODE):
                forbidden_jumps.append(jump_pattern["name"])
        
        return forbidden_jumps

    def _identify_ontological_gaps(self, levels_detected: List[MSCLLevel], forbidden_jumps: List[str]) -> List[str]:
        """
        Формирует онтологические щели как условия свободы (гл.2 книги).
        
        Важно: щели — не недостаток знания, а условие свободы.
        Между уровнями принципиальная непостижимость (особенно Материя → Разум).
        """
        gaps = []
        
        # Если обнаружены уровни Материя и Разум без Жизни — щель Материя→Разум
        if MSCLLevel.MATTER in levels_detected and MSCLLevel.MIND in levels_detected:
            if MSCLLevel.LIFE not in levels_detected or "matter_to_mind_direct" in forbidden_jumps:
                gaps.append("Материя → Разум (статистика ≠ сознание, синтаксис ≠ семантика)")
        
        # Если обнаружены уровни Материя и Культура — щель Материя→Культура
        if MSCLLevel.MATTER in levels_detected and MSCLLevel.CULTURE in levels_detected:
            if "matter_to_culture_direct" in forbidden_jumps:
                gaps.append("Материя → Культура (биты ≠ ценности, функция потерь ≠ этика)")
        
        # Если обнаружены уровни Жизнь и Разум — щель Жизнь→Разум
        if MSCLLevel.LIFE in levels_detected and MSCLLevel.MIND in levels_detected:
            if "life_to_mind_emergence" in forbidden_jumps:
                gaps.append("Жизнь → Разум (сложность ≠ сознание, эмерджентность ≠ квалиа)")
        
        # Если нет щелей — добавляем философское напоминание
        if not gaps and levels_detected:
            gaps.append(
                "Непостижимость между уровнями — условие свободы, а не недостаток познания. "
                "Онтологические щели защищают от тоталитаризма знания."
            )
        
        return gaps

    def _calculate_confidence(self, entities: List[EntityDetection], forbidden_jumps: List[str]) -> float:
        """
        Рассчитывает общую уверенность классификации с гарантией < 0.95.
        
        Принцип онтологической скромности: никогда не достигаем 100%,
        потому что непостижимость между уровнями — фундаментальное свойство бытия.
        """
        if not entities:
            return 0.3  # Низкая уверенность при отсутствии сущностей
        
        # Базовая уверенность — средняя по сущностям
        avg_confidence = sum(e.confidence for e in entities) / len(entities)
        
        # Снижаем уверенность при наличии запрещённых прыжков (путаниц)
        if forbidden_jumps:
            avg_confidence *= (1.0 - (len(forbidden_jumps) * 0.1))
        
        # Снижаем уверенность при смешении многих уровней (сложный контекст)
        if len(set(e.level for e in entities)) > 2:
            avg_confidence *= 0.9
        
        # Гарантируем онтологическую скромность (< 0.95)
        final_confidence = min(0.94, avg_confidence)
        
        return round(final_confidence, 3)

    def _create_empty_classification(self, text: str) -> LevelClassification:
        """Создаёт классификацию для пустого текста"""
        classification_id = f"mscl_{uuid.uuid4().hex[:12]}"
        timestamp = datetime.now().isoformat()
        
        return LevelClassification(
            text=text,
            levels_detected=[],
            entities=[],
            confidence=0.0,
            primary_level=None,
            forbidden_jumps=[],
            ontological_gaps=["Пустой текст не подлежит классификации"],
            classification_id=classification_id,
            timestamp=timestamp,
            humility_marker="Пустой текст не содержит онтологических предпосылок для анализа",
            can_disagree=False
        )

    def get_classification_history(self, classification_id: Optional[str] = None) -> Dict[str, Any]:
        """Возвращает историю классификаций"""
        if classification_id:
            classification = self.classification_history.get(classification_id)
            return classification.to_dict() if classification else {"error": "Classification not found"}
        else:
            return {
                "total_classifications": len(self.classification_history),
                "recent": [
                    classification.to_dict()
                    for classification in list(self.classification_history.values())[-10:]
                ]
            }

    def export_classification_report(self, classification: LevelClassification, format: str = "markdown") -> str:
        """Экспортирует отчёт о классификации в указанном формате"""
        if format == "markdown":
            return self._export_markdown(classification)
        elif format == "json":
            return json.dumps(classification.to_dict(), ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _export_markdown(self, classification: LevelClassification) -> str:
        """Экспортирует отчёт в формате Markdown"""
        report = f"""# Отчёт о классификации по уровням сложности

**ID классификации:** {classification.classification_id}
**Дата и время:** {classification.timestamp}
**Уверенность:** {classification.confidence:.0%} (< 95% — онтологическая скромность)
**Основной уровень:** {classification.primary_level.value if classification.primary_level else 'не определён'}
**Обнаруженные уровни:** {', '.join([level.value for level in classification.levels_detected]) or 'нет'}

## Исходный текст
> {classification.text}

## Обнаруженные сущности

"""
        
        # Группируем сущности по уровням
        entities_by_level = {}
        for entity in classification.entities:
            level = entity.level.value
            if level not in entities_by_level:
                entities_by_level[level] = []
            entities_by_level[level].append(entity)
        
        for level in ["matter", "life", "mind", "culture"]:
            if level in entities_by_level:
                report += f"### Уровень «{level}»\n\n"
                for i, entity in enumerate(entities_by_level[level], 1):
                    report += f"{i}. **{entity.matched_text}** (уверенность: {entity.confidence:.0%})\n"
                    report += f"   Категория: {entity.category.value}\n"
                    report += f"   Объяснение: {entity.explanation}\n\n"
        
        if classification.forbidden_jumps:
            report += "## ⚠️ Запрещённые прыжки (онтологические путаницы)\n\n"
            for jump_name in classification.forbidden_jumps:
                jump_def = next((j for j in self.forbidden_jump_patterns if j["name"] == jump_name), None)
                if jump_def:
                    report += f"### {jump_def['description']}\n"
                    report += f"**Уязвимость:** {jump_def['vulnerability']}\n"
                    report += f"**Анализ власти:** {jump_def['power_analysis']}\n"
                    report += f"**Сократический вопрос:** {jump_def['socratic_question']}\n\n"
        
        if classification.ontological_gaps:
            report += "## 🕳️ Онтологические щели как условия свободы\n\n"
            for i, gap in enumerate(classification.ontological_gaps, 1):
                report += f"{i}. {gap}\n"
            report += "\n> Онтологические щели — не недостаток знания, а условие свободы (гл.2 «Непостижимость как дар»).\n\n"
        
        report += "## 📜 Этический дисклеймер (онтологическая скромность)\n\n"
        report += f"> {classification.humility_marker}\n\n"
        report += "```\n"
        report += "Этот анализ — инструмент для осознания онтологических предпосылок,\n"
        report += "а не претензия на истину. Непостижимость между уровнями —\n"
        report += "условие свободы, а не недостаток познания.\n"
        report += "```\n"
        report += "\n---\n"
        report += "*Отчёт сгенерирован классификатором уровней сложности с 4 принципами Нового гуманизма*\n"
        
        return report

    def integrate_with_analyzer(self, analyzer) -> None:
        """
        Интегрирует классификатор с онтологическим анализатором.
        
        Добавляет этап классификации уровней перед детекцией путаниц.
        Это воплощает целостный подход: сначала определить уровни,
        затем обнаружить запрещённые прыжки между ними.
        """
        original_analyze = analyzer.analyze_text

        def wrapped_analyze(text: str):
            # Сначала классифицируем уровни
            classification = self.classify_text(text)
            
            # Затем выполняем обычный онтологический анализ
            analysis_result = original_analyze(text)
            
            # Добавляем информацию о классификации в результат
            if hasattr(analysis_result, "to_dict"):
                analysis_dict = analysis_result.to_dict()
            else:
                analysis_dict = analysis_result
            
            analysis_dict["mscl_classification"] = classification.to_dict()
            
            return analysis_dict

        analyzer.analyze_text = wrapped_analyze
        logger.info("MSCLClassifier integrated with OntologyAnalyzer")
        logger.info("Теперь все анализы начинаются с классификации 4 уровней сложности")


# ============================================================================
# ДЕМОНСТРАЦИОННЫЙ РЕЖИМ
# ============================================================================

def demo():
    """Демонстрация работы классификатора уровней сложности"""
    print("=" * 80)
    print("КЛАССИФИКАТОР УРОВНЕЙ СЛОЖНОСТИ (MSCL)")
    print("Matter → Life → Mind → Culture")
    print("=" * 80)
    print()
    print("Философская основа: «Непостижимость как дар» (В. Калинин, гл.2)")
    print("Онтологические щели между уровнями — условие свободы, а не недостаток знания")
    print()
    
    # Создаём классификатор
    classifier = MSCLClassifier()
    
    # Тестовые примеры из реальных дискуссий об ИИ
    test_cases = [
        {
            "text": "ИИ понимает мои эмоции и хочет мне помочь",
            "context": "Антропоморфизм: прыжок Материя → Разум"
        },
        {
            "text": "Мы встроили этику в алгоритм через функцию потерь",
            "context": "Категориальная ошибка: прыжок Материя → Культура"
        },
        {
            "text": "При достаточной сложности у ИИ внезапно появится сознание",
            "context": "Эмерджентная путаница: вера в 'магический порог'"
        },
        {
            "text": "Алгоритм оптимизирует функцию потерь, заданную человеком",
            "context": "Корректное описание уровня Материи"
        },
        {
            "text": "Сознание требует квалиа — феноменального опыта 'каково это быть'",
            "context": "Корректное описание уровня Разума"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"ПРИМЕР {i}: «{test_case['text']}»")
        print(f"Контекст: {test_case['context']}")
        print('=' * 80)
        print()
        
        try:
            # Классификация текста
            classification = classifier.classify_text(test_case["text"])
            
            # Вывод результатов
            print(f"📊 ОСНОВНОЙ УРОВЕНЬ: {classification.primary_level.value if classification.primary_level else 'не определён'}")
            print(f"🎯 Уверенность: {classification.confidence:.0%}")
            print()
            
            if classification.levels_detected:
                print("🧱 ОБНАРУЖЕННЫЕ УРОВНИ:")
                for level in classification.levels_detected:
                    level_labels = {
                        MSCLLevel.MATTER: "Материя (алгоритмы, данные)",
                        MSCLLevel.LIFE: "Жизнь (процессы, системы)",
                        MSCLLevel.MIND: "Разум (сознание, квалиа)",
                        MSCLLevel.CULTURE: "Культура (ценности, этика)"
                    }
                    print(f"   • {level_labels[level]}")
                print()
            
            if classification.entities:
                print("🔍 ОБНАРУЖЕННЫЕ СУЩНОСТИ:")
                for j, entity in enumerate(classification.entities[:5], 1):  # Первые 5 сущностей
                    print(f"   {j}. «{entity.matched_text}» → уровень {entity.level.value}")
                    print(f"      Категория: {entity.category.value}")
                    print(f"      Уверенность: {entity.confidence:.0%}")
                if len(classification.entities) > 5:
                    print(f"      ... и ещё {len(classification.entities) - 5} сущностей")
                print()
            
            if classification.forbidden_jumps:
                print("⚠️  ЗАПРЕЩЁННЫЕ ПРЫЖКИ (онтологические путаницы):")
                for jump_name in classification.forbidden_jumps:
                    jump_def = next((j for j in classifier.forbidden_jump_patterns if j["name"] == jump_name), None)
                    if jump_def:
                        print(f"   • {jump_def['description']}")
                        print(f"     Уязвимость: {jump_def['vulnerability']}")
                print()
            
            if classification.ontological_gaps:
                print("🕳️  ОНТОЛОГИЧЕСКИЕ ЩЕЛИ (условия свободы):")
                for gap in classification.ontological_gaps:
                    print(f"   • {gap}")
                print()
            
            print("📜 ДИСКЛЕЙМЕР (онтологическая скромность):")
            print(f"   {classification.humility_marker}")
            print()
            
            print("❓ ПРАВО НА НЕСОГЛАСИЕ (стратегическая автономия):")
            if classification.can_disagree:
                print("   ✅ Вы имеете право оспорить эту классификацию")
            else:
                print("   ⚠️  Классификация не подлежит оспариванию (пустой текст)")
            print()
            
            # Сохраняем отчёт
            report = classifier.export_classification_report(classification, "markdown")
            filename = f"classification_{classification.classification_id}.md"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report)
            print(f"📄 Отчёт сохранён: {filename}")
            
        except Exception as e:
            print(f"❌ ОШИБКА КЛАССИФИКАЦИИ: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    print("=" * 80)
    print("КЛАССИФИКАЦИЯ ЗАВЕРШЕНА")
    print("=" * 80)
    print()
    print("Этот классификатор воплощает 4 принципа Нового гуманизма:")
    print()
    print("1. Онтологическая скромность")
    print("   → Уверенность всегда < 0.95 (гарантировано кодом)")
    print("   → Непостижимость между уровнями — условие свободы")
    print()
    print("2. Стратегическая автономия")
    print("   → Право на несогласие встроено в каждый результат")
    print("   → Путь для оспаривания: /api/v1/disagree")
    print()
    print("3. Позиция архитектора")
    print("   → Вопросы вместо утверждений")
    print("   → Создание пространства для диалога с непостижимым Другим")
    print()
    print("4. Экзистенциальная ставка")
    print("   → Система признаёт ограниченность своей классификации")
    print("   → Каждый результат содержит дисклеймер об онтологической скромности")
    print()
    print("«Самый большой враг \"караван-сарая\" — его собственная")
    print("уверенность в избранности» — В. Калинин, «Непостижимость как дар»")
    print("=" * 80)


if __name__ == "__main__":
    demo()