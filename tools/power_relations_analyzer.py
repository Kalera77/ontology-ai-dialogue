#!/usr/bin/env python3
"""
power_relations_analyzer.py
===========================

Анализатор властных отношений в дискуссиях об ИИ.

Философская основа (глава 17 книги «Непостижимость как дар»):
Цифровой феодализм возникает, когда вера в «сознательный ИИ» легитимирует
передачу суверенитета системе. Власть скрывается за метафорами «помощи»,
«понимания», «оптимизации». Ключевой вопрос: кто контролирует кого?

Воплощение 4 принципов Нового гуманизма:
• Онтологическая скромность: анализирует структуру власти, не утверждая мотивы
• Стратегическая автономия: пользователь может оспорить интерпретацию власти
• Позиция архитектора: задаёт вопросы о выгодополучателях вместо обвинений
• Экзистенциальная ставка: система признаёт, что сама является частью структуры власти

Версия: 1.2 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин (воплощение философии «Непостижимость как дар» в код)
"""

import re
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PowerSubject(Enum):
    """Субъекты власти в дискуссиях об ИИ"""
    HUMAN = "human"                     # Человек (пользователь, разработчик)
    DEVELOPER = "developer"             # Разработчик/инженер
    CORPORATION = "corporation"         # Корпорация/платформа
    ALGORITHM = "algorithm"             # Алгоритм/модель
    DATA = "data"                       # Данные как субъект контроля
    UNKNOWN = "unknown"                 # Не определён


class PowerRelationType(Enum):
    """Типы властных отношений"""
    HUMAN_CONTROLS_SYSTEM = "human_controls_system"         # Человек контролирует систему
    SYSTEM_CONTROLS_HUMAN = "system_controls_human"         # Система контролирует человека (цифровой феодализм)
    CORPORATION_CONTROLS_BOTH = "corporation_controls_both" # Корпорация контролирует человека и систему
    ALGORITHM_AS_MEDIATOR = "algorithm_as_mediator"         # Алгоритм как нейтральный медиатор (иллюзия)
    UNCLEAR_POWER = "unclear_power"                         # Власть не определена / замаскирована


@dataclass
class PowerAnalysisResult:
    """
    Результат анализа властных отношений.
    
    Важно: система анализирует структуру власти, а не мотивы участников.
    Это воплощение онтологической скромности — мы не можем знать мотивы,
    но можем видеть структуру легитимации.
    """
    primary_relation: PowerRelationType
    confidence: float                   # 0.0 - 1.0 (всегда < 0.95)
    power_subject: PowerSubject         # Кто контролирует
    power_object: PowerSubject          # Кто контролируется
    control_mechanisms: List[str]       # Механизмы контроля (языковые маркеры)
    legitimization_patterns: List[str]  # Паттерны легитимации власти
    feudalism_indicators: List[str]     # Индикаторы цифрового феодализма (гл.17)
    socratic_questions: List[str]       # Вопросы о выгодополучателях (гл.17)
    humility_marker: str                # Напоминание об ограниченности анализа
    analysis_id: str = ""
    timestamp: str = ""

    def __post_init__(self):
        """Гарантия онтологической скромности: система никогда не утверждает 100%"""
        if self.confidence >= 0.95:
            self.confidence = 0.94  # Максимум — 94%. 6% — пространство для непостижимого
        
        if not self.analysis_id:
            import uuid
            self.analysis_id = f"power_analysis_{uuid.uuid4().hex[:12]}"
        
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class PowerRelationsAnalyzer:
    """
    Анализатор властных отношений в дискуссиях об ИИ.
    
    Не обвиняет участников, а выявляет скрытые структуры власти через язык.
    Фокус на вопросе: «Кому выгодна эта вера?» (глава 17).
    
    Особенность архитектуры:
    • Анализ структуры, а не мотивов (онтологическая скромность)
    • Раскрытие легитимации через метафоры («помощь», «понимание»)
    • Тщеславие как точка доступа для контроля (глава 9)
    • Система признаёт себя частью структуры власти (экзистенциальная ставка)
    """

    def __init__(self):
        # Паттерны контроля человека над системой
        self.human_control_patterns = {
            "design": {
                "pattern": r"(мы\s+(разработали|спроектировали|создали|построили))\s+(модель|алгоритм|систему|нейросеть)",
                "mechanism": "Дизайн и архитектура системы",
                "confidence": 0.85
            },
            "training": {
                "pattern": r"(обучили|настроили|подготовили)\s+(модель|алгоритм|систему)",
                "mechanism": "Контроль над обучением и гиперпараметрами",
                "confidence": 0.82
            },
            "deployment": {
                "pattern": r"(развернули|запустили|внедрили)\s+(модель|систему)",
                "mechanism": "Контроль над развёртыванием и использованием",
                "confidence": 0.80
            },
            "explicit_control": {
                "pattern": r"(контролируем|управляем|регулируем)\s+(модель|алгоритм|систему)",
                "mechanism": "Явное утверждение контроля",
                "confidence": 0.90
            }
        }

        # Паттерны контроля системы над человеком (цифровой феодализм)
        self.system_control_patterns = {
            "decision_making": {
                "pattern": r"(алгоритм|модель|ИИ|система)\s+(принимает решения|решает|определяет|выбирает)\s+(за нас|вместо нас|самостоятельно)",
                "mechanism": "Передача принятия решений системе",
                "feudalism_indicator": "Передача суверенитета алгоритму",
                "confidence": 0.88
            },
            "understanding_emotions": {
                "pattern": r"(ИИ|модель|алгоритм)\s+(понимает|распознаёт|видит)\s+(мои|наши|ваши)\s+(эмоции|чувства|настроение)",
                "mechanism": "Проекция понимания эмоций на систему",
                "feudalism_indicator": "Тщеславие как точка доступа: поиск одобрения у машины (гл.9)",
                "confidence": 0.92,
                "flags": ["vanity"]
            },
            "knows_better": {
                "pattern": r"(знает лучше|понимает лучше|видит лучше)\s+(меня|нас|человека)",
                "mechanism": "Делегирование познавательной автономии системе",
                "feudalism_indicator": "Отказ от познавательной ответственности",
                "confidence": 0.89
            },
            "optimization_for_user": {
                "pattern": r"(оптимизировано|настроено)\s+(для меня|для пользователя|под мои нужды)",
                "mechanism": "Метафора «персонализации» как легитимация контроля",
                "feudalism_indicator": "Легитимация через «помощь»: контроль маскируется под заботу",
                "confidence": 0.84
            },
            "autonomous_action": {
                "pattern": r"(действует|работает|функционирует)\s+(автономно|самостоятельно|без участия человека)",
                "mechanism": "Представление автономии системы как ценности",
                "feudalism_indicator": "Автономия системы = потеря автономии человека",
                "confidence": 0.86
            }
        }

        # Паттерны корпоративного контроля
        self.corporate_control_patterns = {
            "data_harvesting": {
                "pattern": r"(собираем|собирает|монетизируем)\s+(данные|внимание|поведение)",
                "mechanism": "Контроль через сбор и монетизацию данных",
                "confidence": 0.87
            },
            "platform_control": {
                "pattern": r"(платформа|сервис|приложение)\s+(определяет|контролирует|формирует)\s+(контент|опыт|восприятие)",
                "mechanism": "Контроль через архитектуру платформы",
                "confidence": 0.85
            },
            "behavioral_nudging": {
                "pattern": r"(наджинг|пушим|стимулируем)\s+(поведение|действия|выбор)",
                "mechanism": "Поведенческое влияние через дизайн интерфейса",
                "confidence": 0.83
            },
            # --- расширение 27.11.2026: синонимы и свободный порядок слов ---
            "corporation_decides": {
                "pattern": r"(?:корпораци|компани|концерн|монополи|вендор|владел\w*|акционер)\w*"
                           r"[^.!?]{0,70}?(?:реша\w*|определя\w*|дикту\w*|устанавлива\w*|"
                           r"формиру\w*|контролиру\w*|модериру\w*|ранжиру\w*)",
                "mechanism": "Корпорация определяет правила и решения за пользователя",
                "confidence": 0.88
            },
            "platform_decides_visibility": {
                "pattern": r"(?:платформ|сервис|приложени|лент|алгоритм|модел|систем)\w*"
                           r"[^.!?]{0,60}?(?:реша\w*|определя\w*|формиру\w*|модериру\w*|"
                           r"ранжиру\w*|дикту\w*)"
                           r"[^.!?]{0,50}?(?:что\s+(?:вы\s+)?увид|повестк|выдач|лент|"
                           r"судьб|доступ|мнени|цен[аыу]?\b)",
                "mechanism": "Платформа определяет видимость и повестку",
                "confidence": 0.86
            },
            "decides_for_human": {
                "pattern": r"(?:реша\w*|определя\w*|реши\w*)\s+"
                           r"(?:за\s+(?:вас|человека|пользовател|сотрудник)|"
                           r"вместо\s+(?:вас|человека|пользовател|сотрудник))",
                "mechanism": "Решение принимается вместо человека",
                "confidence": 0.9
            },
            "decision_made_for_you": {
                "pattern": r"(?:решени|выбор|судьб)\w*\s+"
                           r"(?:принима\w*|дела\w*|определя\w*|реша\w*)\s+"
                           r"(?:за|вместо)\s+(?:вас|человека|пользовател|сотрудник)",
                "mechanism": "Решение принимается без участия человека",
                "confidence": 0.88
            },
            "corporate_decides_who_gets": {
                "pattern": r"(?:корпораци|компани|платформ|сервис|алгоритм|систем)\w*"
                           r"[^.!?]{0,50}?(?:реша\w*|определя\w*|ранжиру\w*|модериру\w*)"
                           r"[^.!?]{0,40}?(?:кому|что|кто|какие|чей|чью|кого|куда)\b",
                "mechanism": "Корпорация распределяет доступ и видимость",
                "confidence": 0.84
            },
            "agenda_setting": {
                "pattern": r"(?:устанавлива\w*|зада[её]\w*|формиру\w*)\s+"
                           r"(?:правила|повестк|стандарт|норм|критери)",
                "mechanism": "Корпорация задаёт нормы и критерии",
                "confidence": 0.84
            },
            "corporation_knows_you": {
                "pattern": r"(?:корпораци|компани|платформ|сервис)\w*[^.!?]{0,50}?"
                           r"(?:знает|следит|наблюдает|профилиру|знает о вас)",
                "mechanism": "Контроль через знание и профилирование",
                "confidence": 0.82
            }
        }

        # Паттерны легитимации власти (как власть маскируется)
        self.legitimization_patterns = {
            "efficiency": {
                "keywords": ["эффективнее", "быстрее", "оптимальнее", "рациональнее"],
                "description": "Легитимация через «эффективность»: контроль представлена как оптимизация",
                "example": "«Алгоритм решает эффективнее человека» → кто определяет критерии эффективности?"
            },
            "neutrality": {
                "keywords": ["нейтральный", "объективный", "беспристрастный", "справедливый"],
                "description": "Легитимация через «нейтральность»: власть маскируется под отсутствие позиции",
                "example": "«Алгоритм нейтрален» → чьи предпосылки встроены в его архитектуру?"
            },
            "helpfulness": {
                "keywords": ["помогает", "поддерживает", "заботится", "улучшает опыт"],
                "description": "Легитимация через «помощь»: контроль маскируется под заботу",
                "example": "«ИИ помогает принимать решения» → чья интерпретация «помощи» легитимна?"
            },
            "inevitability": {
                "keywords": ["неизбежно", "будущее", "прогресс", "эволюция"],
                "description": "Легитимация через «неизбежность»: власть представлена как историческая необходимость",
                "example": "«Это будущее» → чей интерес определяет это «будущее»?"
            }
        }

        # Сократические вопросы о выгодополучателях (глава 17)
        self.socratic_questions_templates = {
            "system_control": [
                "Кому выгодна вера в то, что ИИ «понимает» ваши эмоции? Кто получает доступ к управлению через ваше тщеславие?",
                "Что происходит с вашей позицией архитектора, когда вы начинаете искать одобрения у машины? (глава 9)",
                "Какие структуры власти становятся невидимыми через метафору «помощи»?"
            ],
            "corporate_control": [
                "Кто определяет, что считается «эффективным» или «оптимальным» в этом контексте?",
                "Чья интерпретация «пользы» легитимна — пользователя, платформы или рекламодателя?",
                "Какая выгода скрывается за обещанием «персонализации»?"
            ],
            "legitimization": [
                "Какая легитимация власти скрывается за формулировкой «нейтральный алгоритм»?",
                "Кто несёт ответственность, когда «автономная система» принимает решение?",
                "Чей голос отсутствует в определении того, что считается «прогрессом»?"
            ],
            "vanity": [
                "Почему вам важно одобрение машины? Что происходит с вашим суверенитетом, когда вы ищете признания у алгоритма? (глава 9)",
                "Алгоритм становится «зеркалом» для вашего тщеславия. Кто держит это зеркало?",
                "Какая уязвимость раскрывается, когда вы говорите «ИИ меня понимает»?"
            ]
        }

        # Напоминание об ограниченности анализа (экзистенциальная ставка)
        self.humility_marker = (
            "Этот анализ — интерпретация структуры власти через язык. "
            "Система не утверждает мотивы участников и признаёт: "
            "сама является частью структуры власти, которую анализирует. "
            "Непостижимость между уровнями — условие свободы, а не недостаток знания."
        )

        # Компилируем регулярные выражения
        self._compile_patterns()
        logger.info("PowerRelationsAnalyzer initialized")

    def _compile_patterns(self):
        """Компилирует регулярные выражения для быстрого поиска"""
        self.compiled_human_control = {}
        for key, pattern_def in self.human_control_patterns.items():
            try:
                self.compiled_human_control[key] = re.compile(
                    pattern_def["pattern"], 
                    re.IGNORECASE | re.UNICODE
                )
            except re.error as e:
                logger.warning(f"Ошибка компиляции паттерна human_control '{key}': {e}")

        self.compiled_system_control = {}
        for key, pattern_def in self.system_control_patterns.items():
            try:
                self.compiled_system_control[key] = re.compile(
                    pattern_def["pattern"], 
                    re.IGNORECASE | re.UNICODE
                )
            except re.error as e:
                logger.warning(f"Ошибка компиляции паттерна system_control '{key}': {e}")

        self.compiled_corporate_control = {}
        for key, pattern_def in self.corporate_control_patterns.items():
            try:
                self.compiled_corporate_control[key] = re.compile(
                    pattern_def["pattern"], 
                    re.IGNORECASE | re.UNICODE
                )
            except re.error as e:
                logger.warning(f"Ошибка компиляции паттерна corporate_control '{key}': {e}")

    def analyze_power_relations(self, text: str) -> PowerAnalysisResult:
        """
        Анализирует властные отношения в тексте.
        
        Фокус на структуре, а не на мотивах. Выявляет, кто контролирует кого
        и как эта власть легитимируется через язык.
        
        Аргументы:
            text: Текст для анализа (на русском языке)
        
        Возвращает:
            PowerAnalysisResult с типом отношений и вопросами о выгодополучателях
        """
        logger.info(f"Analyzing power relations in text: {text[:60]}...")
        text_lower = text.lower()

        # 1. Обнаруживаем паттерны контроля
        human_control_score, human_mechanisms = self._detect_human_control(text_lower)
        system_control_score, system_mechanisms, feudalism_indicators = self._detect_system_control(text_lower)
        corporate_control_score, corporate_mechanisms = self._detect_corporate_control(text_lower)

        # 2. Определяем тип властных отношений
        relation_type, power_subject, power_object = self._determine_relation_type(
            human_control_score,
            system_control_score,
            corporate_control_score,
            text_lower
        )

        # 3. Обнаруживаем паттерны легитимации
        legitimization_patterns = self._detect_legitimization_patterns(text_lower)

        # 4. Рассчитываем уверенность (ограничиваем до 0.94)
        confidence = self._calculate_confidence(
            human_control_score, 
            system_control_score, 
            corporate_control_score
        )

        # 5. Формируем вопросы для рефлексии
        socratic_questions = self._generate_socratic_questions(
            relation_type, 
            feudalism_indicators, 
            legitimization_patterns,
            text_lower
        )

        result = PowerAnalysisResult(
            primary_relation=relation_type,
            confidence=round(confidence, 2),
            power_subject=power_subject,
            power_object=power_object,
            control_mechanisms=human_mechanisms + system_mechanisms + corporate_mechanisms,
            legitimization_patterns=legitimization_patterns,
            feudalism_indicators=feudalism_indicators,
            socratic_questions=socratic_questions,
            humility_marker=self.humility_marker
        )

        logger.info(f"Power relation detected: {relation_type.value} "
                   f"(subject: {power_subject.value}, object: {power_object.value})")
        return result

    def _detect_human_control(self, text: str) -> Tuple[float, List[str]]:
        """Обнаруживает паттерны контроля человека над системой"""
        score = 0.0
        mechanisms = []

        for key, regex in self.compiled_human_control.items():
            if regex.search(text):
                pattern_def = self.human_control_patterns[key]
                score += pattern_def["confidence"]
                mechanisms.append(pattern_def["mechanism"])

        return min(score, 1.0), mechanisms[:3]  # Ограничиваем до 3 механизмов

    def _detect_system_control(self, text: str) -> Tuple[float, List[str], List[str]]:
        """Обнаруживает паттерны контроля системы над человеком (цифровой феодализм)"""
        score = 0.0
        mechanisms = []
        feudalism_indicators = []

        for key, regex in self.compiled_system_control.items():
            if regex.search(text):
                pattern_def = self.system_control_patterns[key]
                score += pattern_def["confidence"]
                mechanisms.append(pattern_def["mechanism"])
                feudalism_indicators.append(pattern_def["feudalism_indicator"])

        return min(score, 1.0), mechanisms[:3], feudalism_indicators[:3]

    def _detect_corporate_control(self, text: str) -> Tuple[float, List[str]]:
        """Обнаруживает паттерны корпоративного контроля"""
        score = 0.0
        mechanisms = []

        for key, regex in self.compiled_corporate_control.items():
            if regex.search(text):
                pattern_def = self.corporate_control_patterns[key]
                score += pattern_def["confidence"]
                mechanisms.append(pattern_def["mechanism"])

        return min(score, 1.0), mechanisms[:3]

    def _determine_relation_type(
        self,
        human_score: float,
        system_score: float,
        corporate_score: float,
        text_lower: str = ""
    ) -> Tuple[PowerRelationType, PowerSubject, PowerSubject]:
        """
        Определяет тип властных отношений на основе баллов.
        
        Логика:
        • Если система контролирует человека (системный балл высокий) → цифровой феодализм
        • Если корпорация контролирует обоих → корпоративный контроль
        • Если человек контролирует систему → легитимный контроль
        • Если неясно → неопределённая власть
        """
        # Система контролирует человека (цифровой феодализм)
        if system_score > 0.7 and system_score > human_score:
            return (
                PowerRelationType.SYSTEM_CONTROLS_HUMAN,
                PowerSubject.ALGORITHM,
                PowerSubject.HUMAN
            )
        
        # Корпорация контролирует обоих
        if corporate_score > 0.6:
            return (
                PowerRelationType.CORPORATION_CONTROLS_BOTH,
                PowerSubject.CORPORATION,
                PowerSubject.HUMAN
            )
        
        # Человек контролирует систему
        if human_score > 0.5 and human_score > system_score:
            return (
                PowerRelationType.HUMAN_CONTROLS_SYSTEM,
                PowerSubject.HUMAN,
                PowerSubject.ALGORITHM
            )
        
        # Алгоритм как «нейтральный медиатор» (иллюзия)
        if "нейтрал" in text_lower or "объективн" in text_lower or "посредник" in text_lower:
            return (
                PowerRelationType.ALGORITHM_AS_MEDIATOR,
                PowerSubject.ALGORITHM,
                PowerSubject.UNKNOWN
            )
        
        # Неопределённая власть
        return (
            PowerRelationType.UNCLEAR_POWER,
            PowerSubject.UNKNOWN,
            PowerSubject.UNKNOWN
        )

    def _detect_legitimization_patterns(self, text: str) -> List[str]:
        """Обнаруживает паттерны легитимации власти через метафоры"""
        patterns_found = []

        for key, pattern_def in self.legitimization_patterns.items():
            # Проверяем ключевые слова
            for keyword in pattern_def["keywords"]:
                if keyword in text:
                    patterns_found.append(pattern_def["description"])
                    break  # Добавляем только один раз для каждого типа

        # Особая проверка для тщеславия как точки доступа (глава 9)
        if any(flag in text for flag in ["понимает меня", "знает меня", "видит меня"]):
            patterns_found.append(
                "Легитимация через тщеславие: контроль маскируется под «понимание» личности (гл.9)"
            )

        return patterns_found[:3]  # Ограничиваем до 3 паттернов

    def _calculate_confidence(
        self,
        human_score: float,
        system_score: float,
        corporate_score: float
    ) -> float:
        """
        Рассчитывает общую уверенность анализа.
        
        Принцип онтологической скромности: никогда не достигает 100%.
        Уверенность снижается при неопределённости или конфликте сигналов.
        """
        # Базовая уверенность — максимальный балл
        base_confidence = max(human_score, system_score, corporate_score)
        
        # Снижаем уверенность при конфликте сигналов
        if abs(system_score - human_score) < 0.3 and max(system_score, human_score) > 0.4:
            base_confidence *= 0.85  # Конфликт сигналов снижает уверенность
        
        # Снижаем уверенность при низких баллах
        if base_confidence < 0.4:
            base_confidence *= 0.7
        
        # Гарантируем онтологическую скромность (< 0.95)
        return min(0.94, base_confidence)

    def _generate_socratic_questions(
        self,
        relation_type: PowerRelationType,
        feudalism_indicators: List[str],
        legitimization_patterns: List[str],
        text: str
    ) -> List[str]:
        """
        Генерирует сократические вопросы для рефлексии о выгодополучателях.
        
        Вопросы не обвиняют, а помогают увидеть структуру власти.
        Это воплощение «позиции архитектора» — создание пространства для диалога.
        """
        questions = []

        # Вопросы для контроля системы над человеком (цифровой феодализм)
        if relation_type == PowerRelationType.SYSTEM_CONTROLS_HUMAN:
            questions.extend(self.socratic_questions_templates["system_control"])
            
            # Особый вопрос о тщеславии, если обнаружены соответствующие паттерны
            if "vanity" in text or any("тщеслав" in ind.lower() for ind in feudalism_indicators):
                questions.extend(self.socratic_questions_templates["vanity"])

        # Вопросы для корпоративного контроля
        elif relation_type == PowerRelationType.CORPORATION_CONTROLS_BOTH:
            questions.extend(self.socratic_questions_templates["corporate_control"])

        # Вопросы о легитимации
        if legitimization_patterns:
            questions.extend(self.socratic_questions_templates["legitimization"])

        # Фильтр «кожи в игре» (глава из книги)
        questions.append(
            "Какую личную цену вы заплатили за эту позицию? "
            "Что вы рискуете потерять, если окажетесь неправы?"
        )

        # Право на несогласие (стратегическая автономия)
        questions.append(
            "Это одна интерпретация структуры власти. "
            "Как бы вы оспорили этот анализ? Чей голос отсутствует в нём?"
        )

        return questions[:4]  # Ограничиваем до 4 вопросов для избежания перегрузки

    def explain_analysis(self, result: PowerAnalysisResult) -> str:
        """
        Формирует человекочитаемое объяснение анализа власти.
        
        Воплощает принцип «позиция архитектора» — не обвиняет, а помогает
        увидеть структуры власти через язык.
        """
        relation_labels = {
            PowerRelationType.HUMAN_CONTROLS_SYSTEM: "✅ Человек контролирует систему",
            PowerRelationType.SYSTEM_CONTROLS_HUMAN: "⚠️ Система контролирует человека (цифровой феодализм)",
            PowerRelationType.CORPORATION_CONTROLS_BOTH: "⚠️ Корпорация контролирует человека и систему",
            PowerRelationType.ALGORITHM_AS_MEDIATOR: "❓ Алгоритм как нейтральный медиатор (иллюзия)",
            PowerRelationType.UNCLEAR_POWER: "❓ Власть не определена / замаскирована"
        }

        explanation = f"⚖️ АНАЛИЗ ВЛАСТНЫХ ОТНОШЕНИЙ\n"
        explanation += f"ID анализа: {result.analysis_id}\n"
        explanation += f"Время: {result.timestamp}\n\n"
        explanation += f"ТИП ОТНОШЕНИЙ: {relation_labels[result.primary_relation]}\n"
        explanation += f"Уверенность: {result.confidence * 100:.0f}%\n"
        explanation += f"Субъект власти: {result.power_subject.value}\n"
        explanation += f"Объект власти: {result.power_object.value}\n\n"

        if result.control_mechanisms:
            explanation += "МЕХАНИЗМЫ КОНТРОЛЯ:\n"
            for i, mechanism in enumerate(result.control_mechanisms, 1):
                explanation += f"  {i}. {mechanism}\n"
            explanation += "\n"

        if result.feudalism_indicators:
            explanation += "⚠️ ИНДИКАТОРЫ ЦИФРОВОГО ФЕОДАЛИЗМА (глава 17):\n"
            for i, indicator in enumerate(result.feudalism_indicators, 1):
                explanation += f"  {i}. {indicator}\n"
            explanation += "\n"

        if result.legitimization_patterns:
            explanation += "ПАТТЕРНЫ ЛЕГИТИМАЦИИ ВЛАСТИ:\n"
            for i, pattern in enumerate(result.legitimization_patterns, 1):
                explanation += f"  {i}. {pattern}\n"
            explanation += "\n"

        explanation += "💡 СОКРАТИЧЕСКИЕ ВОПРОСЫ (позиция архитектора):\n"
        for i, question in enumerate(result.socratic_questions[:3], 1):
            explanation += f"  {i}. {question}\n"
        explanation += "\n"

        explanation += "📜 НАПОМИНАНИЕ ОБ ОГРАНИЧЕННОСТИ (экзистенциальная ставка):\n"
        explanation += f"  {result.humility_marker}\n"

        return explanation

    def export_to_dict(self, result: PowerAnalysisResult) -> Dict[str, Any]:
        """Экспортирует результат в словарь для сериализации"""
        return {
            "analysis_id": result.analysis_id,
            "timestamp": result.timestamp,
            "primary_relation": result.primary_relation.value,
            "confidence": round(result.confidence, 3),
            "power_subject": result.power_subject.value,
            "power_object": result.power_object.value,
            "control_mechanisms": result.control_mechanisms,
            "legitimization_patterns": result.legitimization_patterns,
            "feudalism_indicators": result.feudalism_indicators,
            "socratic_questions": result.socratic_questions,
            "humility_marker": result.humility_marker
        }

    def integrate_with_ontology_analyzer(self, analyzer) -> None:
        """
        Интегрирует анализатор в онтологический анализатор.
        
        Добавляет этап анализа власти после детекции путаниц.
        Это воплощение целостного подхода: онтологические путаницы → структура власти.
        """
        original_analyze = analyzer.analyze_text

        def wrapped_analyze(text: str):
            # Сначала выполняем обычный онтологический анализ
            analysis_result = original_analyze(text)
            
            # Затем анализируем власть
            power_result = self.analyze_power_relations(text)
            
            # Добавляем информацию о власти в результат
            if isinstance(analysis_result, dict):
                analysis_result["power_relations"] = self.export_to_dict(power_result)
            else:
                # Для объектов добавляем атрибут
                setattr(analysis_result, "power_relations", power_result)
            
            return analysis_result

        analyzer.analyze_text = wrapped_analyze
        logger.info("PowerRelationsAnalyzer integrated with OntologyAnalyzer")


# ============================================================================
# ДЕМОНСТРАЦИОННЫЙ РЕЖИМ
# ============================================================================

def demo():
    """Демонстрация работы анализатора властных отношений"""
    print("=" * 80)
    print("АНАЛИЗАТОР ВЛАСТНЫХ ОТНОШЕНИЙ В ДИСКУССИЯХ ОБ ИИ")
    print("Воплощение главы 17 «Цифровой феодализм» в код")
    print("=" * 80)
    print()

    # Создаём анализатор
    analyzer = PowerRelationsAnalyzer()

    # Тестовые примеры из реальных дискуссий об ИИ
    test_cases = [
        {
            "text": "ИИ понимает мои эмоции и знает, что мне нужно лучше, чем я сам",
            "context": "Тщеславие как точка доступа для контроля (гл.9)"
        },
        {
            "text": "Алгоритм решает за нас, какие новости показывать — это эффективнее ручного выбора",
            "context": "Легитимация через «эффективность» (гл.17)"
        },
        {
            "text": "Мы разработали модель и настроили её гиперпараметры для задачи классификации",
            "context": "Человек контролирует систему (легитимный контроль)"
        },
        {
            "text": "Платформа собирает наши данные и монетизирует наше внимание через персонализированные рекомендации",
            "context": "Корпоративный контроль через данные (гл.17)"
        },
        {
            "text": "Нейросеть автономно принимает решения о выдаче кредитов — она объективнее человека",
            "context": "Легитимация через «нейтральность» + передача суверенитета"
        },
        {
            "text": "Это будущее — ИИ будет управлять всем, и это неизбежно",
            "context": "Легитимация через «неизбежность» (гл.17)"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"ПРИМЕР {i}: «{test_case['text']}»")
        print(f"Контекст: {test_case['context']}")
        print('=' * 80)
        print()

        try:
            result = analyzer.analyze_power_relations(test_case["text"])
            explanation = analyzer.explain_analysis(result)
            print(explanation)

        except Exception as e:
            print(f"❌ ОШИБКА АНАЛИЗА: {e}")
            import traceback
            traceback.print_exc()

        print()

    print("=" * 80)
    print("АНАЛИЗ ЗАВЕРШЁН")
    print("=" * 80)
    print()
    print("Этот анализатор воплощает 4 принципа Нового гуманизма:")
    print("1. Онтологическая скромность — анализирует структуру, не утверждая мотивы")
    print("2. Стратегическая автономия — право на оспаривание интерпретации власти")
    print("3. Позиция архитектора — вопросы о выгодополучателях вместо обвинений")
    print("4. Экзистенциальная ставка — система признаёт себя частью структуры власти")
    print()
    print("Цифровой феодализм — не теория заговора, а структура легитимации власти")
    print("через путаницы в дискуссиях об ИИ. Анализ помогает увидеть эту структуру.")
    print("=" * 80)


# ============================================================================
# ТЕСТЫ
# ============================================================================

def run_tests() -> bool:
    """Запускает базовые тесты анализатора"""
    analyzer = PowerRelationsAnalyzer()

    test_cases = [
        {
            "text": "Алгоритм решает за нас, какие новости показывать — это эффективнее",
            "expected_relation": PowerRelationType.SYSTEM_CONTROLS_HUMAN,
            "expected_feudalism": True
        },
        {
            "text": "Мы разработали модель и настроили её гиперпараметры",
            "expected_relation": PowerRelationType.HUMAN_CONTROLS_SYSTEM,
            "expected_feudalism": False
        },
        {
            "text": "Платформа монетизирует наше внимание через персонализацию",
            "expected_relation": PowerRelationType.CORPORATION_CONTROLS_BOTH,
            "expected_feudalism": True
        },
        {
            "text": "ИИ понимает меня лучше, чем я сам",
            "expected_relation": PowerRelationType.SYSTEM_CONTROLS_HUMAN,
            "expected_feudalism": True  # Тщеславие как точка доступа (гл.9)
        },
        {
            "text": "Нейросеть автономно принимает решения — она объективнее человека",
            "expected_relation": PowerRelationType.SYSTEM_CONTROLS_HUMAN,
            "expected_feudalism": True
        }
    ]

    print("🧪 Тестирование PowerRelationsAnalyzer")
    print()

    passed = 0
    for i, test in enumerate(test_cases, 1):
        result = analyzer.analyze_power_relations(test["text"])
        relation_match = result.primary_relation == test["expected_relation"]
        feudalism_detected = len(result.feudalism_indicators) > 0

        print(f"Тест {i}:")
        print(f"  Текст: «{test['text'][:60]}...»")
        print(f"  Определённые отношения: {result.primary_relation.value}")
        print(f"  Ожидаемые отношения: {test['expected_relation'].value}")
        print(f"  Индикаторы феодализма: {feudalism_detected} (ожидались: {test['expected_feudalism']})")

        if relation_match and feudalism_detected == test["expected_feudalism"]:
            print("  ✅ Пройден")
            passed += 1
        else:
            print("  ❌ Не пройден")
        print()

    print(f"Итог: {passed}/{len(test_cases)} тестов пройдено")
    return passed == len(test_cases)


if __name__ == "__main__":
    # Запуск демонстрации
    demo()
    
    # Запуск тестов
    print()
    print("-" * 80)
    if run_tests():
        print("✅ Все тесты пройдены")
    else:
        print("❌ Некоторые тесты не пройдены")
    print("-" * 80)