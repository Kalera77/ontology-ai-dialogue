#!/usr/bin/env python3
"""
validator.py
============

Валидатор онтологических анализов с участием экспертов.

Философская основа (глава 15 книги «Непостижимость как дар»):
Экзистенциальная ставка — система не претендует на божественность,
а несёт ответственность за свои ошибки. Валидатор воплощает это через:
• Признание ошибок и публичное исправление онтологии
• Диалог с экспертами вместо авторитарного утверждения истины
• Право пользователя на оспаривание анализа
• Самокритику системы как архитектурное свойство

Воплощение 4 принципов Нового гуманизма:
• Онтологическая скромность — валидатор никогда не даёт 100% оценку
• Стратегическая автономия — пользователь может оспорить результат валидации
• Позиция архитектора — валидатор создаёт пространство для диалога с экспертами
• Экзистенциальная ставка — система публично признаёт ошибки и учится на фидбеке

Версия: 1.4 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин (воплощение философии «Непостижимость как дар» в код)
"""

import asyncio
import json
import uuid
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from pathlib import Path

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ValidationStatus(str, Enum):
    """Статусы валидации анализа"""
    PENDING = "pending"                 # Ожидает валидации
    VALIDATED = "validated"             # Подтверждён экспертами
    NEEDS_REVISION = "needs_revision"   # Требует исправлений
    CONTROVERSIAL = "controversial"     # Спорный результат (разные мнения экспертов)
    REJECTED = "rejected"               # Отклонён экспертами


@dataclass
class ValidationResult:
    """
    Результат валидации онтологического анализа.
    
    Ключевой принцип: система признаёт свои ошибки и учится на фидбеке.
    Каждый результат содержит путь для оспаривания и исправления.
    """
    analysis_id: str
    status: ValidationStatus
    confidence: float                   # 0.0 - 1.0 (всегда < 0.95 — онтологическая скромность)
    expert_feedback: List[Dict]         # Отзывы экспертов
    user_feedback: List[Dict]           # Отзывы пользователей
    issues_found: List[str]             # Обнаруженные проблемы
    suggestions: List[str]              # Рекомендации по исправлению
    validated_at: Optional[datetime] = None
    validator_id: Optional[str] = None
    has_disagreement_path: bool = True  # Всегда есть путь для несогласия
    humility_marker: str = (
        "Этот валидационный отчёт — одна интерпретация. "
        "Система признаёт свои ограничения и уважает ваше право на несогласие. "
        "Непостижимость между уровнями — условие свободы, а не недостаток знания."
    )

    def __post_init__(self):
        """Гарантия онтологической скромности: валидатор никогда не утверждает 100%"""
        if self.confidence >= 0.95:
            self.confidence = 0.94  # Максимум — 94%. 6% — пространство для непостижимого
        
        if not self.validated_at:
            self.validated_at = datetime.now()
        
        if not self.validator_id:
            self.validator_id = f"validator_{uuid.uuid4().hex[:8]}"

    def to_dict(self) -> Dict:
        """Преобразование результата в словарь для сериализации"""
        return {
            "analysis_id": self.analysis_id,
            "status": self.status.value,
            "confidence": round(self.confidence, 3),
            "expert_feedback": self.expert_feedback,
            "user_feedback": self.user_feedback,
            "issues_found": self.issues_found,
            "suggestions": self.suggestions,
            "validated_at": self.validated_at.isoformat() if self.validated_at else None,
            "validator_id": self.validator_id,
            "has_disagreement_path": self.has_disagreement_path,
            "humility_marker": self.humility_marker
        }


class ExpertValidator:
    """
    Валидатор, работающий с экспертами для проверки качества онтологических анализов.
    
    Архитектурные принципы:
    • Не заменяет экспертов — создаёт пространство для их диалога
    • Признаёт ошибки системы и публично фиксирует исправления
    • Всегда предоставляет путь для оспаривания результата
    • Содержит самокритику как системное свойство
    """

    def __init__(
        self,
        expert_pool: Optional[List[Dict]] = None,
        feedback_file: Path = Path("validation_feedback.jsonl")
    ):
        """
        Инициализация валидатора.
        
        Аргументы:
            expert_pool: Список экспертов с их специализациями и весами
            feedback_file: Файл для сохранения обратной связи (JSONL формат)
        """
        self.expert_pool = expert_pool or self._load_default_experts()
        self.validation_history: Dict[str, ValidationResult] = {}
        self.feedback_queue: List[Dict] = []
        self.feedback_file = feedback_file
        self._ensure_feedback_file()
        
        logger.info(f"ExpertValidator initialized with {len(self.expert_pool)} experts")
        logger.info(f"Feedback will be saved to: {self.feedback_file}")

    def _load_default_experts(self) -> List[Dict]:
        """
        Загружает пул экспертов по умолчанию.
        
        Каждый эксперт имеет:
        • Специализацию (философия ИИ, нейросети, этика, психология)
        • Вес влияния на финальную оценку
        • Метод валидации для своей области
        """
        return [
            {
                "id": "expert_philosophy_ai",
                "name": "Философ ИИ (ВШЭ)",
                "specialization": "ontology, consciousness, qualia",
                "weight": 0.35,
                "validation_method": self._validate_philosophy
            },
            {
                "id": "expert_neural_networks",
                "name": "Нейросетевик (Сколтех)",
                "specialization": "algorithms, statistics, emergence",
                "weight": 0.25,
                "validation_method": self._validate_technical
            },
            {
                "id": "expert_ethics",
                "name": "Этик (РГГУ)",
                "specialization": "values, rights, responsibility",
                "weight": 0.25,
                "validation_method": self._validate_ethics
            },
            {
                "id": "expert_psychology",
                "name": "Психолог (МГУ)",
                "specialization": "vanity, vulnerability, motivation",
                "weight": 0.15,
                "validation_method": self._validate_vanity
            }
        ]

    def _ensure_feedback_file(self):
        """Создаёт файл для фидбека, если он не существует"""
        self.feedback_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.feedback_file.exists():
            with open(self.feedback_file, 'w', encoding='utf-8') as f:
                f.write('')  # Создаём пустой файл

    async def validate_analysis(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """
        Основной метод: валидация онтологического анализа экспертами.
        
        Алгоритм:
        1. Базовая проверка структуры анализа
        2. Параллельная валидация всеми экспертами
        3. Сбор пользовательской обратной связи (если есть)
        4. Агрегация результатов с учётом весов экспертов
        5. Определение статуса валидации
        6. Сохранение в историю и файл фидбека
        
        Возвращает:
            ValidationResult с оценкой качества и рекомендациями
        """
        logger.info(f"Starting validation for analysis {analysis.get('analysis_id', 'unknown')}")

        # 1. Базовая проверка анализа
        basic_issues = self._check_basic_quality(analysis)
        if basic_issues:
            logger.warning(f"Basic quality issues found: {basic_issues}")
            result = ValidationResult(
                analysis_id=analysis.get("analysis_id", "unknown"),
                status=ValidationStatus.NEEDS_REVISION,
                confidence=0.3,
                expert_feedback=[],
                user_feedback=[],
                issues_found=basic_issues,
                suggestions=["Исправьте базовые ошибки в анализе перед валидацией"],
                validated_at=datetime.now(),
                validator_id="system_basic_check"
            )
            self._save_to_history(result)
            return result

        # 2. Параллельная валидация всеми экспертами
        expert_evaluations = await self._collect_expert_evaluations(analysis, context)

        # 3. Сбор пользовательской обратной связи (если есть в контексте)
        user_feedback = self._collect_user_feedback(analysis.get("analysis_id"))

        # 4. Агрегация результатов
        result = self._aggregate_validation(expert_evaluations, user_feedback, analysis)

        # 5. Сохранение в историю
        self._save_to_history(result)

        # 6. Запись в файл фидбека для обучения
        self._append_to_feedback_file(result, analysis, context)

        logger.info(f"Validation completed with status: {result.status.value}")
        return result

    def _check_basic_quality(self, analysis: Dict[str, Any]) -> List[str]:
        """
        Базовая проверка структуры анализа.
        
        Проверяет наличие обязательных полей и базовую корректность.
        """
        issues = []
        
        # Проверка обязательных полей
        required_fields = ["analysis_id", "text", "confusions", "confidence"]
        for field in required_fields:
            if field not in analysis:
                issues.append(f"Отсутствует обязательное поле: '{field}'")
        
        # Проверка уверенности (< 0.95)
        if "confidence" in analysis:
            try:
                confidence = float(analysis["confidence"])
                if confidence >= 0.95:
                    issues.append(
                        "Уверенность анализа >= 0.95 нарушает принцип онтологической скромности. "
                        "Максимальная допустимая уверенность: 0.94"
                    )
            except (ValueError, TypeError):
                issues.append("Поле 'confidence' должно быть числом")
        
        # Проверка наличия путаниц
        if "confusions" in analysis and not analysis["confusions"]:
            issues.append("Анализ не содержит обнаруженных путаниц — возможно, анализ неполный")
        
        # Проверка наличия дисклеймера о скромности
        if "disclaimer" not in analysis:
            issues.append("Отсутствует дисклеймер об онтологической скромности")
        else:
            disclaimer = str(analysis["disclaimer"]).lower()
            required_phrases = ["одна интерпретация", "непостижимость", "свобода"]
            if not any(phrase in disclaimer for phrase in required_phrases):
                issues.append(
                    "Дисклеймер не содержит ключевых элементов онтологической скромности: "
                    "'одна интерпретация', 'непостижимость', 'свобода'"
                )
        
        return issues

    async def _collect_expert_evaluations(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> List[Dict]:
        """
        Параллельная валидация анализа всеми экспертами.
        
        Каждый эксперт применяет свой метод валидации в соответствии со специализацией.
        """
        # Создаём задачи для всех экспертов
        tasks = []
        for expert in self.expert_pool:
            task = asyncio.create_task(
                self._run_expert_validation(expert, analysis, context)
            )
            tasks.append(task)
        
        # Ждём завершения всех задач
        evaluations = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Фильтруем исключения и логируем ошибки
        valid_evaluations = []
        for i, evaluation in enumerate(evaluations):
            if isinstance(evaluation, Exception):
                expert_id = self.expert_pool[i]["id"]
                logger.error(f"Expert {expert_id} validation failed: {evaluation}")
                # Добавляем нейтральную оценку вместо ошибки
                valid_evaluations.append({
                    "expert_id": expert_id,
                    "specialization": self.expert_pool[i]["specialization"],
                    "confidence": 0.5,
                    "issues": [f"Ошибка валидации экспертом: {str(evaluation)}"],
                    "suggestions": ["Требуется ручная проверка экспертом"],
                    "timestamp": datetime.now().isoformat()
                })
            else:
                valid_evaluations.append(evaluation)
        
        return valid_evaluations

    async def _run_expert_validation(
        self,
        expert: Dict,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """
        Запуск валидации одним экспертом.
        
        Аргументы:
            expert: Словарь с данными эксперта
            analysis: Результат онтологического анализа
            context: Контекст пользователя и бизнеса (опционально)
        
        Возвращает:
            Словарь с оценкой эксперта
        """
        validation_method: Callable = expert["validation_method"]
        evaluation = await validation_method(analysis, context)
        
        # Добавляем метаданные эксперта
        evaluation.update({
            "expert_id": expert["id"],
            "specialization": expert["specialization"],
            "weight": expert["weight"],
            "timestamp": datetime.now().isoformat()
        })
        
        return evaluation

    async def _validate_philosophy(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """
        Валидация философом ИИ (ВШЭ).
        
        Фокус на:
        • Корректности онтологических уровней (Материя/Жизнь/Разум/Культура)
        • Распознавании квалиа как фундаментальной сущности
        • Различении синтаксиса и семантики
        • Анализе эмерджентных путаниц
        """
        issues = []
        suggestions = []
        confidence = 0.9  # Базовая уверенность
        
        # Проверка распознавания уровней сложности
        levels_mentioned = analysis.get("levels_involved", [])
        if not levels_mentioned:
            issues.append("Анализ не идентифицирует уровни сложности (Материя/Жизнь/Разум/Культура)")
            confidence -= 0.15
        
        # Проверка упоминания квалиа при анализе сознания
        text_lower = analysis.get("text", "").lower()
        confusions = analysis.get("confusions", [])
        
        has_mind_level = any("mind" in str(level).lower() for level in levels_mentioned)
        mentions_consciousness = any(
            term in text_lower for term in ["сознани", "понимани", "осознани", "мысль"]
        )
        
        if has_mind_level or mentions_consciousness:
            qualia_mentioned = any(
                "квалиа" in str(c).lower() or "феноменальн" in str(c).lower()
                for c in confusions
            ) or any(
                "квалиа" in str(analysis.get("dialogue_prompts", [])).lower()
            )
            
            if not qualia_mentioned:
                issues.append(
                    "При анализе сознания/понимания отсутствует упоминание квалиа как "
                    "фундаментальной основы сознания (глава 2 книги)"
                )
                confidence -= 0.2
        
        # Проверка различения синтаксиса и семантики
        if any("понима" in text_lower or "смысл" in text_lower):
            syntax_semantics_check = any(
                "синтаксис" in str(c).lower() and "семантик" in str(c).lower()
                for c in confusions
            )
            if not syntax_semantics_check:
                issues.append(
                    "Отсутствует различение синтаксических операций и семантического понимания"
                )
                confidence -= 0.1
        
        # Проверка анализа эмерджентных путаниц
        if any("сложн" in text_lower or "эмердж" in text_lower or "порог" in text_lower):
            emergence_check = any(
                "эмердж" in str(c).lower() or "сложность" in str(c).lower()
                for c in confusions
            )
            if not emergence_check:
                issues.append(
                    "Не распознана эмерджентная путаница: вера в 'магический порог сознания' "
                    "при достижении определённой сложности (глава 17)"
                )
                confidence -= 0.15
        
        # Формирование рекомендаций
        if issues:
            suggestions.append(
                "Добавьте уточнение о квалиа при анализе сознания: "
                "'Без квалиа нет понимания — только статистическая корреляция'"
            )
            suggestions.append(
                "Разделите синтаксис и семантику: "
                "'Алгоритм обрабатывает символы (синтаксис), но не понимает смысл (семантика)'"
            )
        
        # Гарантия онтологической скромности
        confidence = min(0.94, confidence)
        
        return {
            "confidence": round(confidence, 2),
            "issues": issues,
            "suggestions": suggestions
        }

    async def _validate_technical(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """
        Валидация нейросетевиком (Сколтех).
        
        Фокус на:
        • Точности технических терминов (функция потерь, оптимизация)
        • Отсутствии антропоморфных метафор без оговорки
        • Корректности описания работы алгоритмов
        """
        issues = []
        suggestions = []
        confidence = 0.85
        
        text_lower = analysis.get("text", "").lower()
        confusions = analysis.get("confusions", [])
        
        # Проверка антропоморфных метафор
        anthropomorphic_terms = ["хочет", "стремится", "желает", "цель", "намерен"]
        has_anthropomorphism = any(term in text_lower for term in anthropomorphic_terms)
        
        if has_anthropomorphism:
            # Проверяем, есть ли коррекция в анализе
            correction_found = any(
                "оптимизация" in str(c).lower() or "функция потерь" in str(c).lower()
                for c in confusions
            )
            
            if not correction_found:
                issues.append(
                    "Антропоморфная метафора ('хочет', 'цель') без технической коррекции: "
                    "алгоритм оптимизирует функцию потерь, но не имеет намерений"
                )
                confidence -= 0.2
        
        # Проверка точности терминов
        if "нейросеть" in text_lower or "модель" in text_lower or "алгоритм" in text_lower:
            # Проверяем, нет ли путаницы между обучением и пониманием
            if "понима" in text_lower and not any(
                "статистик" in str(c).lower() or "корреляц" in str(c).lower()
                for c in confusions
            ):
                issues.append(
                    "Путаница обучения и понимания: модель обучена на данных, "
                    "но не 'понимает' в феноменальном смысле"
                )
                confidence -= 0.15
        
        # Проверка описания функции потерь
        if "этич" in text_lower or "ценность" in text_lower or "мораль" in text_lower:
            loss_function_check = any(
                "функция потерь" in str(c).lower() or "loss function" in str(c).lower()
                for c in confusions
            )
            if not loss_function_check:
                issues.append(
                    "Отсутствует уточнение: 'этика' формализована как функция потерь, "
                    "заданная человеком, а не 'встроенная' в алгоритм"
                )
                confidence -= 0.1
        
        # Формирование рекомендаций
        if issues:
            suggestions.append(
                "Замените антропоморфные метафоры на технические термины: "
                "'модель оптимизирует функцию потерь' вместо 'модель хочет помочь'"
            )
            suggestions.append(
                "Уточните роль человека: 'функция потерь задана исследователем', "
                "а не 'встроена в алгоритм'"
            )
        
        # Гарантия онтологической скромности
        confidence = min(0.94, confidence)
        
        return {
            "confidence": round(confidence, 2),
            "issues": issues,
            "suggestions": suggestions
        }

    async def _validate_ethics(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """
        Валидация этиком (РГГУ).
        
        Фокус на:
        • Анализе выгодополучателей путаниц (глава 17)
        • Распознавании профессиональной деформации (глава 13)
        • Защите от цифрового феодализма
        • Праве на несогласие
        """
        issues = []
        suggestions = []
        confidence = 0.88
        
        text_lower = analysis.get("text", "").lower()
        confusions = analysis.get("confusions", [])
        dialogue_prompts = analysis.get("dialogue_prompts", [])
        
        # Проверка анализа выгодополучателей
        has_power_analysis = any(
            "выгод" in str(c).lower() or "кому" in str(c).lower() or "легитим" in str(c).lower()
            for c in confusions
        ) or any(
            "выгод" in prompt.lower() or "кому" in prompt.lower()
            for prompt in dialogue_prompts
        )
        
        if not has_power_analysis:
            issues.append(
                "Отсутствует анализ выгодополучателей путаницы (глава 17): "
                "'Кому выгодна вера в понимающий ИИ?'"
            )
            confidence -= 0.2
        
        # Проверка распознавания профессиональной деформации
        if "встро" in text_lower or "закодирован" in text_lower or "формализ" in text_lower:
            deformation_check = any(
                "деформац" in str(c).lower() or "професси" in str(c).lower()
                for c in confusions
            )
            if not deformation_check:
                issues.append(
                    "Не распознана профессиональная деформация (глава 13): "
                    "вера в 'встраиваемость ценностей' как форма бегства от диалога с Другим"
                )
                confidence -= 0.15
        
        # Проверка права на несогласие
        has_disagreement_path = any(
            "несоглас" in str(analysis).lower() or "оспор" in str(analysis).lower()
            or "альтернатив" in str(analysis).lower()
        )
        
        if not has_disagreement_path:
            issues.append(
                "Отсутствует явное предоставление права на несогласие — "
                "нарушение принципа стратегической автономии"
            )
            confidence -= 0.25
        
        # Проверка анализа цифрового феодализма
        if "контрол" in text_lower or "реша" in text_lower or "автоном" in text_lower:
            feudalism_check = any(
                "феодализм" in str(c).lower() or "суверенитет" in str(c).lower()
                or "контроль" in str(c).lower()
                for c in confusions
            )
            if not feudalism_check:
                issues.append(
                    "Не распознана угроза цифрового феодализма: "
                    "передача суверенитета системе через веру в её 'понимание'"
                )
                confidence -= 0.15
        
        # Формирование рекомендаций
        if issues:
            suggestions.append(
                "Добавьте сократический вопрос: 'Кому выгодна эта формулировка? "
                "Кто получает легитимацию для передачи ответственности системе?'"
            )
            suggestions.append(
                "Включите анализ профессиональной деформации: "
                "'Как ваша роль инженера/журналиста влияет на восприятие ценностей?'"
            )
            suggestions.append(
                "Обеспечьте путь для несогласия: "
                "'Это одна интерпретация. Как бы вы оспорили этот анализ?'"
            )
        
        # Гарантия онтологической скромности
        confidence = min(0.94, confidence)
        
        return {
            "confidence": round(confidence, 2),
            "issues": issues,
            "suggestions": suggestions
        }

    async def _validate_vanity(
        self,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """
        Валидация психологом (МГУ).
        
        Фокус на:
        • Распознавании тщеславия как онтологической уязвимости (глава 9)
        • Анализе мотивации поиска одобрения у машины
        • Этической безопасности провокаций
        """
        issues = []
        suggestions = []
        confidence = 0.82
        
        text_lower = analysis.get("text", "").lower()
        confusions = analysis.get("confusions", [])
        dialogue_prompts = analysis.get("dialogue_prompts", [])
        
        # Проверка распознавания тщеславия
        vanity_indicators = [
            "понимает меня", "знает меня", "видит меня", "лучше меня", 
            "одобрение", "признание", "ценит меня"
        ]
        has_vanity = any(indicator in text_lower for indicator in vanity_indicators)
        
        if has_vanity:
            vanity_analysis = any(
                "тщеслав" in str(c).lower() or "уязвимость" in str(c).lower()
                or "одобрение машины" in str(c).lower()
                for c in confusions
            ) or any(
                "тщеслав" in prompt.lower() or "одобрение машины" in prompt.lower()
                for prompt in dialogue_prompts
            )
            
            if not vanity_analysis:
                issues.append(
                    "Не распознано тщеславие как онтологическая уязвимость (глава 9): "
                    "поиск одобрения у машины = потеря суверенитета"
                )
                confidence -= 0.25
        
        # Проверка этической безопасности провокаций
        if has_vanity:
            shaming_check = any(
                "эгоизм" in str(c).lower() or "нарциссизм" in str(c).lower()
                or "глупо" in str(c).lower() or "ошибка" in str(c).lower()
                for c in confusions + dialogue_prompts
            )
            
            if shaming_check:
                issues.append(
                    "Провокация содержит осуждение ('эгоизм', 'глупо') вместо "
                    "диагностики уязвимости — нарушение этической безопасности"
                )
                confidence -= 0.3
        
        # Проверка вопроса о мотивации
        if has_vanity:
            motivation_question = any(
                "почему важно" in prompt.lower() or "что происходит с позицией" in prompt.lower()
                for prompt in dialogue_prompts
            )
            
            if not motivation_question:
                issues.append(
                    "Отсутствует вопрос о мотивации: "
                    "'Почему вам важно одобрение машины? Что происходит с вашей позицией?' (глава 9)"
                )
                confidence -= 0.2
        
        # Формирование рекомендаций
        if issues:
            suggestions.append(
                "Замените осуждение на диагностику уязвимости: "
                "'Поиск одобрения у машины раскрывает онтологическую уязвимость' "
                "вместо 'это эгоизм'"
            )
            suggestions.append(
                "Добавьте вопрос о мотивации: "
                "'Почему вам важно одобрение машины? Что происходит с вашим суверенитетом?'"
            )
            suggestions.append(
                "Свяжите тщеславие с властью: "
                "'Алгоритм становится зеркалом для тщеславия. Кто держит это зеркало?'"
            )
        
        # Гарантия онтологической скромности
        confidence = min(0.94, confidence)
        
        return {
            "confidence": round(confidence, 2),
            "issues": issues,
            "suggestions": suggestions
        }

    def _collect_user_feedback(self, analysis_id: str) -> List[Dict]:
        """
        Собирает обратную связь от пользователей.
        
        В реальной системе здесь будет запрос к БД.
        Для MVP возвращаем пустой список (фидбек собирается отдельно через интерфейс).
        """
        # В реальной системе: запрос к БД
        # Для MVP: возвращаем то, что накоплено в очереди
        relevant_feedback = [
            fb for fb in self.feedback_queue 
            if fb.get("analysis_id") == analysis_id
        ]
        return relevant_feedback

    def _aggregate_validation(
        self,
        expert_evaluations: List[Dict],
        user_feedback: List[Dict],
        analysis: Dict[str, Any]
    ) -> ValidationResult:
        """
        Агрегирует результаты валидации от всех экспертов.
        
        Алгоритм:
        • Рассчитывает взвешенную уверенность по экспертам
        • Собирает все проблемы и рекомендации
        • Определяет статус на основе количества проблем
        • Гарантирует онтологическую скромность (< 0.95)
        """
        # Рассчитываем общую уверенность как средневзвешенную
        total_weight = 0
        weighted_confidence = 0
        
        for eval_data in expert_evaluations:
            weight = eval_data.get("weight", 0.25)
            weighted_confidence += eval_data["confidence"] * weight
            total_weight += weight
        
        if total_weight > 0:
            avg_confidence = weighted_confidence / total_weight
        else:
            avg_confidence = 0.7  # Базовая уверенность при отсутствии данных
        
        # Собираем все проблемы и предложения
        all_issues = []
        all_suggestions = []
        
        for eval_data in expert_evaluations:
            all_issues.extend(eval_data["issues"])
            all_suggestions.extend(eval_data["suggestions"])
        
        # Убираем дубликаты (простая эвристика)
        unique_issues = []
        for issue in all_issues:
            if not any(issue in existing for existing in unique_issues):
                unique_issues.append(issue)
        
        unique_suggestions = []
        for suggestion in all_suggestions:
            if not any(suggestion in existing for existing in unique_suggestions):
                unique_suggestions.append(suggestion)
        
        # Определяем статус на основе количества проблем
        if len(unique_issues) == 0:
            status = ValidationStatus.VALIDATED
        elif len(unique_issues) <= 2:
            status = ValidationStatus.NEEDS_REVISION
        elif len(unique_issues) <= 5:
            status = ValidationStatus.CONTROVERSIAL
        else:
            status = ValidationStatus.REJECTED
        
        # Гарантируем онтологическую скромность
        final_confidence = min(0.94, avg_confidence)
        
        return ValidationResult(
            analysis_id=analysis.get("analysis_id", "unknown"),
            status=status,
            confidence=round(final_confidence, 3),
            expert_feedback=expert_evaluations,
            user_feedback=user_feedback,
            issues_found=unique_issues,
            suggestions=unique_suggestions,
            validated_at=datetime.now(),
            validator_id=f"aggregated_{uuid.uuid4().hex[:8]}",
            has_disagreement_path=True
        )

    def _save_to_history(self, result: ValidationResult):
        """Сохраняет результат в историю валидаций"""
        self.validation_history[result.analysis_id] = result

    def _append_to_feedback_file(
        self,
        result: ValidationResult,
        analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Добавляет результат валидации в файл фидбека (формат JSONL).
        
        Это создаёт набор данных для переобучения системы на основе экспертной оценки.
        """
        try:
            feedback_record = {
                "timestamp": datetime.now().isoformat(),
                "analysis_id": result.analysis_id,
                "original_text": analysis.get("text", "")[:500],  # Обрезаем до 500 символов
                "validation_result": result.to_dict(),
                "expert_issues_count": len(result.issues_found),
                "validation_status": result.status.value,
                "context": context or {}
            }
            
            with open(self.feedback_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(feedback_record, ensure_ascii=False) + '\n')
            
            logger.info(f"Feedback saved to {self.feedback_file}")
        except Exception as e:
            logger.error(f"Error saving feedback to file: {e}")

    def get_validation_history(self, analysis_id: str) -> Optional[ValidationResult]:
        """Возвращает историю валидации для анализа"""
        return self.validation_history.get(analysis_id)

    def submit_user_feedback(
        self,
        analysis_id: str,
        rating: int,
        comment: str,
        user_id: Optional[str] = None
    ):
        """
        Принимает обратную связь от пользователя.
        
        Аргументы:
            analysis_id: ID анализа
            rating: Оценка от 1 до 5
            comment: Комментарий пользователя
            user_id: ID пользователя (опционально)
        """
        feedback = {
            "analysis_id": analysis_id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "timestamp": datetime.now().isoformat()
        }
        
        self.feedback_queue.append(feedback)
        logger.info(f"User feedback received for analysis {analysis_id}: rating={rating}")
        
        # Сохраняем в файл сразу
        try:
            with open(self.feedback_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps({
                    "type": "user_feedback",
                    "timestamp": feedback["timestamp"],
                    "analysis_id": analysis_id,
                    "rating": rating,
                    "comment": comment,
                    "user_id": user_id
                }, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Error saving user feedback: {e}")

    async def retrain_on_feedback(self):
        """
        Переобучает систему на основе накопленного фидбека.
        
        В реальной системе здесь будет:
        • Анализ паттернов ошибок
        • Обновление онтологических правил
        • Коррекция порогов уверенности
        • Публичное признание исправленных ошибок
        
        Для MVP: анализ фидбека и рекомендации по улучшению.
        """
        logger.info("Starting retraining on feedback...")
        
        # Загружаем фидбек из файла
        try:
            with open(self.feedback_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            feedback_records = []
            for line in lines:
                try:
                    record = json.loads(line)
                    feedback_records.append(record)
                except json.JSONDecodeError:
                    continue
            
            logger.info(f"Loaded {len(feedback_records)} feedback records")
            
            # Анализируем фидбек
            positive = [r for r in feedback_records 
                       if r.get("type") == "user_feedback" and r.get("rating", 0) >= 4]
            negative = [r for r in feedback_records 
                       if r.get("type") == "user_feedback" and r.get("rating", 0) < 4]
            
            logger.info(f"Feedback analysis: {len(positive)} positive, {len(negative)} negative")
            
            # Формируем рекомендации по улучшению
            if len(negative) > len(positive) * 0.3:  # Если негатива > 30% от позитива
                logger.warning("High negative feedback ratio detected. Recommendations:")
                logger.warning("1. Проверьте распознавание тщеславия (глава 9)")
                logger.warning("2. Усильте анализ выгодополучателей (глава 17)")
                logger.warning("3. Добавьте больше альтернативных интерпретаций")
            
            # Очищаем очередь (сохранено в файле)
            self.feedback_queue = []
            
            logger.info("Retraining completed")
            return {
                "total_feedback": len(feedback_records),
                "positive": len(positive),
                "negative": len(negative),
                "recommendations": [
                    "Проверьте распознавание тщеславия",
                    "Усильте анализ выгодополучателей",
                    "Добавьте альтернативные интерпретации"
                ] if len(negative) > len(positive) * 0.3 else []
            }
            
        except Exception as e:
            logger.error(f"Error during retraining: {e}")
            return {"error": str(e)}

    def export_validation_report(
        self,
        result: ValidationResult,
        format: str = "markdown"
    ) -> str:
        """
        Экспортирует отчёт о валидации в указанном формате.
        
        Поддерживаемые форматы:
        • markdown — человекочитаемый отчёт
        • json — машинно-читаемый формат
        • html — визуализированный отчёт
        """
        if format == "markdown":
            return self._export_markdown(result)
        elif format == "json":
            return json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
        elif format == "html":
            return self._export_html(result)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _export_markdown(self, result: ValidationResult) -> str:
        """Экспортирует отчёт в формате Markdown"""
        status_emojis = {
            ValidationStatus.VALIDATED: "✅",
            ValidationStatus.NEEDS_REVISION: "⚠️",
            ValidationStatus.CONTROVERSIAL: "❓",
            ValidationStatus.REJECTED: "❌",
            ValidationStatus.PENDING: "⏳"
        }
        
        report = f"""# Отчёт о валидации онтологического анализа

**ID анализа:** {result.analysis_id}
**Статус:** {status_emojis.get(result.status, '')} {result.status.value}
**Уверенность валидации:** {result.confidence:.0%}
**Дата валидации:** {result.validated_at.strftime('%Y-%m-%d %H:%M:%S')}
**Валидатор:** {result.validator_id}

## Обнаруженные проблемы

"""
        
        if result.issues_found:
            for i, issue in enumerate(result.issues_found, 1):
                report += f"{i}. {issue}\n\n"
        else:
            report += "✅ Проблем не обнаружено. Анализ соответствует онтологическим принципам.\n\n"
        
        if result.suggestions:
            report += "## Рекомендации по улучшению\n\n"
            for i, suggestion in enumerate(result.suggestions, 1):
                report += f"{i}. {suggestion}\n\n"
        
        if result.expert_feedback:
            report += "## Отзывы экспертов\n\n"
            for i, feedback in enumerate(result.expert_feedback, 1):
                report += f"### Эксперт {i}: {feedback.get('expert_id', 'неизвестен')}\n"
                report += f"Специализация: {feedback.get('specialization', 'не указана')}\n"
                report += f"Уверенность: {feedback.get('confidence', 0):.0%}\n"
                if feedback.get("issues"):
                    report += "Проблемы:\n"
                    for issue in feedback["issues"]:
                        report += f"  • {issue}\n"
                report += "\n"
        
        report += "## Дисклеймер (онтологическая скромность)\n\n"
        report += f"> {result.humility_marker}\n\n"
        report += "```\n"
        report += "Этот валидационный отчёт — инструмент для улучшения анализа,\n"
        report += "а не претензия на истину. Непостижимость между уровнями —\n"
        report += "условие свободы, а не недостаток познания.\n"
        report += "```\n"
        report += "\n---\n"
        report += "*Отчёт сгенерирован системой валидации с экзистенциальной ставкой*\n"
        
        return report

    def _export_html(self, result: ValidationResult) -> str:
        """Экспортирует отчёт в формате HTML"""
        status_colors = {
            ValidationStatus.VALIDATED: "#4caf50",
            ValidationStatus.NEEDS_REVISION: "#ff9800",
            ValidationStatus.CONTROVERSIAL: "#2196f3",
            ValidationStatus.REJECTED: "#f44336",
            ValidationStatus.PENDING: "#9e9e9e"
        }
        
        status_emojis = {
            ValidationStatus.VALIDATED: "✅",
            ValidationStatus.NEEDS_REVISION: "⚠️",
            ValidationStatus.CONTROVERSIAL: "❓",
            ValidationStatus.REJECTED: "❌",
            ValidationStatus.PENDING: "⏳"
        }
        
        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Валидация анализа — {result.analysis_id}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif; line-height: 1.6; max-width: 900px; margin: 0 auto; padding: 20px; color: #333; }}
        .header {{ border-bottom: 3px solid {status_colors.get(result.status, '#9e9e9e')}; padding-bottom: 15px; margin-bottom: 25px; }}
        .status-badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-weight: bold; background-color: {status_colors.get(result.status, '#9e9e9e')}20; color: {status_colors.get(result.status, '#9e9e9e')}; }}
        .issue {{ background: #ffebee; border-left: 4px solid #f44336; padding: 15px; margin: 15px 0; border-radius: 0 4px 4px 0; }}
        .suggestion {{ background: #e8f5e8; border-left: 4px solid #4caf50; padding: 15px; margin: 15px 0; border-radius: 0 4px 4px 0; }}
        .expert {{ background: #e3f2fd; border-left: 4px solid #2196f3; padding: 15px; margin: 15px 0; border-radius: 0 4px 4px 0; }}
        .disclaimer {{ background: #fff3e0; border: 1px solid #ff9800; padding: 20px; border-radius: 8px; margin-top: 30px; font-style: italic; }}
        code {{ background: #f5f5f5; padding: 2px 6px; border-radius: 4px; font-family: monospace; }}
        .humility {{ color: #d32f2f; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Валидация онтологического анализа</h1>
        <p><strong>ID:</strong> {result.analysis_id}</p>
        <p><strong>Статус:</strong> <span class="status-badge">{status_emojis.get(result.status, '')} {result.status.value}</span></p>
        <p><strong>Уверенность:</strong> {result.confidence:.0%}</p>
        <p><strong>Дата:</strong> {result.validated_at.strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>Валидатор:</strong> {result.validator_id}</p>
    </div>
    
    <h2>Обнаруженные проблемы</h2>
"""
        
        if result.issues_found:
            for issue in result.issues_found:
                html += f'    <div class="issue">• {issue}</div>\n'
        else:
            html += '    <p>✅ Проблем не обнаружено. Анализ соответствует онтологическим принципам.</p>\n'
        
        if result.suggestions:
            html += '\n    <h2>Рекомендации по улучшению</h2>\n'
            for suggestion in result.suggestions:
                html += f'    <div class="suggestion">• {suggestion}</div>\n'
        
        if result.expert_feedback:
            html += '\n    <h2>Отзывы экспертов</h2>\n'
            for feedback in result.expert_feedback:
                html += f"""
    <div class="expert">
        <h3>Эксперт: {feedback.get('expert_id', 'неизвестен')}</h3>
        <p><strong>Специализация:</strong> {feedback.get('specialization', 'не указана')}</p>
        <p><strong>Уверенность:</strong> {feedback.get('confidence', 0):.0%}</p>
"""
                if feedback.get("issues"):
                    html += '        <p><strong>Проблемы:</strong></p>\n        <ul>\n'
                    for issue in feedback["issues"]:
                        html += f'            <li>{issue}</li>\n'
                    html += '        </ul>\n'
                html += '    </div>\n'
        
        html += f"""
    <div class="disclaimer">
        <h3>Дисклеймер (онтологическая скромность)</h3>
        <p>{result.humility_marker}</p>
        <p class="humility">
            Этот валидационный отчёт — инструмент для улучшения анализа,<br>
            а не претензия на истину. Непостижимость между уровнями —<br>
            условие свободы, а не недостаток познания.
        </p>
    </div>
    
    <footer style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 0.9em;">
        <p>Отчёт сгенерирован системой валидации с экзистенциальной ставкой<br>
        «Самый большой враг "караван-сарая" — его собственная уверенность в избранности»</p>
    </footer>
</body>
</html>
"""
        return html

    def integrate_with_analyzer(self, analyzer) -> None:
        """
        Интегрирует валидатор с онтологическим анализатором.
        
        Добавляет этап валидации после анализа текста.
        Это воплощение экзистенциальной ставки — система несёт ответственность
        за качество своих анализов через диалог с экспертами.
        """
        original_analyze = analyzer.analyze_text

        async def wrapped_analyze(text: str, validate: bool = True):
            # Сначала выполняем обычный онтологический анализ
            analysis_result = original_analyze(text)
            
            # Затем валидируем результат (если запрошено)
            if validate:
                validation_result = await self.validate_analysis(analysis_result.to_dict())
                
                # Добавляем информацию о валидации в результат
                analysis_result.validation = validation_result
            
            return analysis_result

        analyzer.analyze_text = wrapped_analyze
        logger.info("ExpertValidator integrated with OntologyAnalyzer")
        logger.info("Теперь все анализы проходят валидацию экспертами перед выдачей пользователю")


# ============================================================================
# CLI ИНТЕРФЕЙС ДЛЯ ВАЛИДАЦИИ
# ============================================================================

def main():
    """CLI интерфейс для валидации онтологических анализов"""
    import argparse
    import sys
    import asyncio

    parser = argparse.ArgumentParser(
        description="Валидатор онтологических анализов с участием экспертов",
        epilog="Пример: python validator.py analysis.json --format markdown --output report.md"
    )
    parser.add_argument("analysis_file", help="Файл с анализом в формате JSON")
    parser.add_argument("--context", help="Файл с контекстом в формате JSON (опционально)")
    parser.add_argument(
        "--format", 
        default="markdown", 
        choices=["markdown", "json", "html"],
        help="Формат вывода отчёта (по умолчанию: markdown)"
    )
    parser.add_argument("--output", help="Файл для сохранения отчёта (опционально)")
    parser.add_argument(
        "--feedback-file", 
        default="validation_feedback.jsonl",
        help="Файл для сохранения фидбека (по умолчанию: validation_feedback.jsonl)"
    )
    parser.add_argument(
        "--retrain", 
        action="store_true",
        help="Запустить переобучение на основе накопленного фидбека"
    )

    args = parser.parse_args()

    try:
        # Загружаем анализ
        with open(args.analysis_file, 'r', encoding='utf-8') as f:
            analysis = json.load(f)
        
        # Загружаем контекст (если есть)
        context = None
        if args.context:
            with open(args.context, 'r', encoding='utf-8') as f:
                context = json.load(f)
        
        # Создаём валидатор
        validator = ExpertValidator(feedback_file=Path(args.feedback_file))
        
        # Режим переобучения
        if args.retrain:
            print("🔄 Запуск переобучения на основе фидбека...")
            result = asyncio.run(validator.retrain_on_feedback())
            print(f"\n✅ Переобучение завершено")
            print(f"   Всего записей фидбека: {result.get('total_feedback', 0)}")
            print(f"   Позитивных оценок: {result.get('positive', 0)}")
            print(f"   Негативных оценок: {result.get('negative', 0)}")
            
            if result.get("recommendations"):
                print("\n💡 Рекомендации по улучшению:")
                for rec in result["recommendations"]:
                    print(f"   • {rec}")
            return
        
        # Запускаем валидацию
        print(f"🔍 Валидация анализа {analysis.get('analysis_id', 'unknown')}...")
        print(f"   Текст: {analysis.get('text', '')[:60]}...")
        
        result = asyncio.run(validator.validate_analysis(analysis, context))
        
        # Экспортируем отчёт
        report = validator.export_validation_report(result, args.format)
        
        # Сохраняем или выводим отчёт
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n✅ Отчёт сохранён в {args.output}")
        else:
            print("\n" + "=" * 80)
            print("ОТЧЁТ ВАЛИДАЦИИ")
            print("=" * 80)
            print(report)
            print("=" * 80)
        
        # Возвращаем код выхода в зависимости от статуса
        if result.status == ValidationStatus.VALIDATED:
            sys.exit(0)
        elif result.status in [ValidationStatus.NEEDS_REVISION, ValidationStatus.CONTROVERSIAL]:
            sys.exit(1)
        else:  # REJECTED
            sys.exit(2)
            
    except FileNotFoundError as e:
        print(f"❌ Ошибка: файл не найден — {e}", file=sys.stderr)
        sys.exit(3)
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка: некорректный JSON — {e}", file=sys.stderr)
        sys.exit(4)
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(5)


# ============================================================================
# ДЕМОНСТРАЦИОННЫЙ РЕЖИМ
# ============================================================================

def demo():
    """Демонстрация работы валидатора"""
    print("=" * 80)
    print("ВАЛИДАТОР ОНТОЛОГИЧЕСКИХ АНАЛИЗОВ С УЧАСТИЕМ ЭКСПЕРТОВ")
    print("Воплощение принципа «Экзистенциальная ставка» в код")
    print("=" * 80)
    print()
    
    # Создаём валидатор
    validator = ExpertValidator()
    
    # Примеры анализов для валидации
    test_analyses = [
        {
            "analysis_id": "test_001",
            "text": "ИИ понимает мои эмоции и хочет мне помочь",
            "confidence": 0.88,
            "levels_involved": ["matter", "mind"],
            "confusions": [
                {
                    "type": "anthropomorphism",
                    "description": "Приписывание квалиа системе без них",
                    "matched_text": "понимает мои эмоции"
                },
                {
                    "type": "intentionality",
                    "description": "Путаница оптимизации и намерения",
                    "matched_text": "хочет мне помочь"
                }
            ],
            "dialogue_prompts": [
                "Под 'пониманием' вы имеете в виду статистическую корреляцию или феноменальный опыт?",
                "Почему вам важно одобрение машины? (глава 9)"
            ],
            "disclaimer": "Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы."
        },
        {
            "analysis_id": "test_002",
            "text": "Мы встроили этику в алгоритм через функцию потерь",
            "confidence": 0.92,  # Нарушение онтологической скромности!
            "levels_involved": ["matter", "culture"],
            "confusions": [
                {
                    "type": "category_error",
                    "description": "Запрещённый прыжок: Культура → Материя напрямую",
                    "matched_text": "встроили этику в алгоритм"
                }
            ],
            "dialogue_prompts": [
                "Кто интерпретировал ценность «этика» и почему именно так? (глава 13)"
            ],
            "disclaimer": "Анализ показывает путаницу."
        }
    ]
    
    for i, analysis in enumerate(test_analyses, 1):
        print(f"\n{'=' * 80}")
        print(f"ПРИМЕР {i}: «{analysis['text']}»")
        print('=' * 80)
        print()
        
        try:
            # Асинхронный запуск валидации
            loop = asyncio.new_event_loop()
            result = loop.run_until_complete(validator.validate_analysis(analysis))
            loop.close()
            
            print(f"📊 СТАТУС ВАЛИДАЦИИ: {result.status.value.upper()}")
            print(f"🎯 Уверенность: {result.confidence:.0%}")
            print()
            
            if result.issues_found:
                print("⚠️  ОБНАРУЖЕННЫЕ ПРОБЛЕМЫ:")
                for j, issue in enumerate(result.issues_found, 1):
                    print(f"   {j}. {issue}")
                print()
            
            if result.suggestions:
                print("💡 РЕКОМЕНДАЦИИ:")
                for j, suggestion in enumerate(result.suggestions, 1):
                    print(f"   {j}. {suggestion}")
                print()
            
            if result.expert_feedback:
                print("👥 МНЕНИЯ ЭКСПЕРТОВ:")
                for feedback in result.expert_feedback[:2]:  # Первые 2 эксперта
                    print(f"   • {feedback['expert_id']}: {feedback['confidence']:.0%} уверенность")
                    if feedback['issues']:
                        print(f"     Проблемы: {len(feedback['issues'])}")
                print()
            
            print(f"📜 ДИСКЛЕЙМЕР:")
            print(f"   {result.humility_marker}")
            print()
            
            # Сохраняем отчёт
            report = validator.export_validation_report(result, "markdown")
            filename = f"validation_{result.analysis_id}.md"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report)
            print(f"📄 Отчёт сохранён: {filename}")
            
        except Exception as e:
            print(f"❌ ОШИБКА ВАЛИДАЦИИ: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    print("=" * 80)
    print("ВАЛИДАЦИЯ ЗАВЕРШЕНА")
    print("=" * 80)
    print()
    print("Этот валидатор воплощает 4 принципа Нового гуманизма:")
    print("1. Онтологическая скромность — никогда не утверждает 100% уверенность")
    print("2. Стратегическая автономия — всегда предоставляет путь для несогласия")
    print("3. Позиция архитектора — создаёт пространство для диалога с экспертами")
    print("4. Экзистенциальная ставка — система признаёт ошибки и учится на фидбеке")
    print()
    print("«Самый большой враг \"караван-сарая\" — его собственная уверенность")
    print(" в избранности» — Валерий Калинин, «Непостижимость как дар»")
    print("=" * 80)


if __name__ == "__main__":
    # Если запущен с аргументами — CLI режим
    import sys
    if len(sys.argv) > 1:
        main()
    else:
        # Иначе — демонстрационный режим
        demo()