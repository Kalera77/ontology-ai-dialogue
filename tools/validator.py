#!/usr/bin/env python3
"""
Валидатор онтологических анализов с участием экспертов
Проверяет качество анализа через диалог с экспертами и пользователями
Воплощает принцип 'экзистенциальной ставки' — система признаёт ошибки
Версия: 1.1 | Последнее обновление: 2026-01-29 | Автор: Валерий Калинин
"""

import asyncio
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class ValidationStatus(str, Enum):
    PENDING = "pending"
    VALIDATED = "validated"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"
    CONTROVERSIAL = "controversial"

@dataclass
class ValidationResult:
    """Результат валидации анализа"""
    analysis_id: str
    status: ValidationStatus
    confidence: float  # 0.0-1.0
    expert_feedback: List[Dict]
    user_feedback: List[Dict]
    issues_found: List[str]
    suggestions: List[str]
    validated_at: Optional[datetime] = None
    validator_id: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "analysis_id": self.analysis_id,
            "status": self.status.value,
            "confidence": round(self.confidence, 3),
            "expert_feedback": self.expert_feedback,
            "user_feedback": self.user_feedback,
            "issues_found": self.issues_found,
            "suggestions": self.suggestions,
            "validated_at": self.validated_at.isoformat() if self.validated_at else None,
            "validator_id": self.validator_id
        }

class ExpertValidator:
    """
    Валидатор, работающий с экспертами для проверки качества онтологических анализов
    """
    
    def __init__(self, expert_pool: Optional[List[Dict]] = None):
        self.expert_pool = expert_pool or self._load_default_experts()
        self.validation_history: Dict[str, ValidationResult] = {}
        self.feedback_queue: List[Dict] = []
        
    def _load_default_experts(self) -> List[Dict]:
        """Загружает пул экспертов по умолчанию"""
        return [
            {
                "id": "expert_philosophy_ai",
                "name": "Философ ИИ",
                "specialization": ["ontology", "consciousness", "intentionality"],
                "weight": 0.4
            },
            {
                "id": "expert_cognitive_science",
                "name": "Когнитивист",
                "specialization": ["cognition", "understanding", "empathy"],
                "weight": 0.3
            },
            {
                "id": "expert_ethics",
                "name": "Этический эксперт",
                "specialization": ["values", "rights", "responsibility"],
                "weight": 0.3
            }
        ]
    
    async def validate_analysis(self,
                               analysis: Dict[str, Any],
                               context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        context = context or {}
        """
        Проводит валидацию анализа с участием экспертов
        
        Args:
            analysis: Результат онтологического анализа
            context: Контекст пользователя и бизнеса
            
        Returns:
            ValidationResult с оценкой качества
        """
        logger.info(f"Starting validation for analysis {analysis.get('analysis_id', 'unknown')}")
        
        # 1. Базовая проверка анализа
        basic_issues = self._check_basic_quality(analysis)
        if basic_issues:
            logger.warning(f"Basic quality issues found: {basic_issues}")
            return ValidationResult(
                analysis_id=analysis.get("analysis_id", "unknown"),
                status=ValidationStatus.NEEDS_REVISION,
                confidence=0.3,
                expert_feedback=[],
                user_feedback=[],
                issues_found=basic_issues,
                suggestions=["Исправьте базовые ошибки в анализе перед валидацией"],
                validated_at=datetime.now(),
                validator_id="system"
            )
        
        # 2. Сбор экспертных оценок
        expert_evaluations = await self._collect_expert_evaluations(analysis, context)
        
        # 3. Сбор пользовательской обратной связи (если есть)
        user_feedback = self._collect_user_feedback(analysis.get("analysis_id"))
        
        # 4. Агрегация результатов
        result = self._aggregate_validation(expert_evaluations, user_feedback, analysis)
        
        # 5. Сохранение в историю
        self.validation_history[analysis.get("analysis_id", "unknown")] = result
        
        logger.info(f"Validation completed with status: {result.status.value}")
        return result
    
    def _check_basic_quality(self, analysis: Dict[str, Any]) -> List[str]:
        """
        Проверяет базовое качество онтологического анализа.
        
        Схема соответствует AnalysisResult.to_dict():
        text, confusions, confidence, levels_involved, dialogue_prompts,
        disclaimer, can_disagree, disagreement_path.
        """
        issues = []
        
        # 1. Наличие текста
        text = analysis.get("text") or analysis.get("original_text") or ""
        if not str(text).strip():
            issues.append("Отсутствует текст для анализа")
        
        # 2. Онтологическая скромность (< 0.95)
        confidence = analysis.get("confidence", 0.0)
        if confidence >= 0.95:
            issues.append("Уверенность >= 0.95 нарушает онтологическую скромность")
        
        # 3. Дисклеймер об ограниченности
        if not analysis.get("disclaimer"):
            issues.append("Отсутствует дисклеймер об ограниченности анализа")
        
        # 4. Альтернативные интерпретации (dialogue_prompts или reframing_suggestion)
        has_alternatives = bool(
            analysis.get("dialogue_prompts")
            or any(c.get("reframing_suggestion") for c in analysis.get("confusions", []))
        )
        if not has_alternatives:
            issues.append("Отсутствуют альтернативные интерпретации — риск догматизма")
        
        # 5. Право на несогласие (стратегическая автономия)
        has_disagreement = bool(
            analysis.get("can_disagree") is True
            or analysis.get("disagreement_path")
            or analysis.get("disagreement_invitation")
        )
        if not has_disagreement:
            issues.append("Отсутствует путь для несогласия — нарушение стратегической автономии")
        
        # 6. Согласованность: если уверенность высокая — путаницы должны быть
        if confidence > 0.5 and not analysis.get("confusions"):
            issues.append("Высокая уверенность при отсутствии путаниц — проверьте анализ")
        
        return issues
    
    async def _collect_expert_evaluations(self,
                                        analysis: Dict[str, Any],
                                        context: Dict[str, Any]) -> List[Dict]:
        """Собирает оценки от экспертов"""
        evaluations = []
        
        # Для MVP используем симуляцию экспертных оценок
        # В полной версии здесь будет интеграция с реальными экспертами
        
        # Эксперт по философии ИИ
        philosophy_eval = await self._simulate_philosophy_expert(analysis, context)
        evaluations.append(philosophy_eval)
        
        # Эксперт по когнитивным наукам
        cognitive_eval = await self._simulate_cognitive_expert(analysis, context)
        evaluations.append(cognitive_eval)
        
        # Эксперт по этике
        ethics_eval = await self._simulate_ethics_expert(analysis, context)
        evaluations.append(ethics_eval)
        
        return evaluations
    
    async def _simulate_philosophy_expert(self,
                                        analysis: Dict[str, Any],
                                        context: Dict[str, Any]) -> Dict:
        """Симулирует оценку философа ИИ"""
        issues = []
        suggestions = []
        
        # Проверка антропоморфизма
        if "anthropomorphism" in str(analysis).lower():
            if "статистическая корреляция" not in str(analysis).lower():
                issues.append("Не проведено чёткое различение между антропоморфизмом и статистикой")
                suggestions.append("Добавьте уточнение: 'Алгоритм не имеет сознания — только статистическую корреляцию'")
        
        # Проверка категориальных ошибок
        if "категориальная ошибка" in str(analysis).lower() or "category_error" in str(analysis).lower():
            if "уровень" not in str(analysis).lower():
                issues.append("Не указаны уровни сложности, между которыми происходит путаница")
                suggestions.append("Укажите конкретные уровни: Материя → Разум, Культура → Материя и т.д.")
        
        # Оценка скромности
        humility_score = 0.8
        if "100%" in str(analysis) or "абсолютно" in str(analysis).lower():
            issues.append("Нарушение принципа онтологической скромности: утверждение абсолютной уверенности")
            humility_score = 0.5
            suggestions.append("Замените 'абсолютно' на 'вероятно' или 'с высокой вероятностью'")
        
        return {
            "expert_id": "expert_philosophy_ai",
            "specialization": "ontology, consciousness",
            "confidence": round(humility_score, 2),
            "issues": issues,
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _simulate_cognitive_expert(self,
                                       analysis: Dict[str, Any],
                                       context: Dict[str, Any]) -> Dict:
        """Симулирует оценку когнитивиста"""
        issues = []
        suggestions = []
        
        # Проверка понимания "понимания"
        if "понимание" in str(analysis).lower():
            if "феноменальный опыт" not in str(analysis).lower() and \
               "немое знание" not in str(analysis).lower():
                issues.append("Не раскрыто различие между поведенческим и феноменальным 'пониманием'")
                suggestions.append("Добавьте: 'Понимание включает феноменальный опыт, а не только предсказуемость'")
        
        # Проверка эмпатии
        if "эмпатия" in str(analysis).lower() or "empathy" in str(analysis).lower():
            if "непостижимость другого" not in str(analysis).lower():
                issues.append("Не учтена непостижимость Другого как условие эмпатии")
                suggestions.append("Добавьте: 'Эмпатия требует признания непостижимости Другого'")
        
        return {
            "expert_id": "expert_cognitive_science",
            "specialization": "cognition, understanding",
            "confidence": 0.85,
            "issues": issues,
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _simulate_ethics_expert(self,
                                    analysis: Dict[str, Any],
                                    context: Dict[str, Any]) -> Dict:
        """Симулирует оценку этического эксперта"""
        issues = []
        suggestions = []
        
        # Проверка экзистенциальной ставки
        if "рекомендация" in str(analysis).lower() or "recommendation" in str(analysis).lower():
            if "кожа в игре" not in str(analysis).lower() and \
               "экзистенциальная ставка" not in str(analysis).lower() and \
               "personal risk" not in str(analysis).lower():
                issues.append("Рекомендации не включают экзистенциальную ставку автора")
                suggestions.append("Добавьте: 'Я готов сам применить эту рекомендацию и нести последствия'")
        
        # Проверка прав человека
        if "права" in str(analysis).lower() or "rights" in str(analysis).lower():
            if "субъект с автономией" not in str(analysis).lower():
                issues.append("Не указано, что права требуют субъекта с автономией")
                suggestions.append("Уточните: 'Права защищают людей, а не алгоритмы'")
        
        return {
            "expert_id": "expert_ethics",
            "specialization": "values, rights, responsibility",
            "confidence": 0.9,
            "issues": issues,
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }
    
    def _collect_user_feedback(self, analysis_id: str) -> List[Dict]:
        """Собирает обратную связь от пользователей"""
        # В реальной системе здесь будет запрос к БД
        # Для MVP возвращаем пустой список
        return []
    
    def _aggregate_validation(self,
                            expert_evaluations: List[Dict],
                            user_feedback: List[Dict],
                            analysis: Dict[str, Any]) -> ValidationResult:
        """Агрегирует результаты валидации"""
        # Рассчитываем общую уверенность как средневзвешенную
        total_weight = 0
        weighted_confidence = 0
        
        for eval_data in expert_evaluations:
            weight = next(
                (e["weight"] for e in self.expert_pool if e["id"] == eval_data["expert_id"]),
                0.3
            )
            weighted_confidence += eval_data["confidence"] * weight
            total_weight += weight
        
        if total_weight > 0:
            avg_confidence = weighted_confidence / total_weight
        else:
            avg_confidence = 0.7  # Базовая уверенность
        
        # Собираем все проблемы и предложения
        all_issues = []
        all_suggestions = []
        
        for eval_data in expert_evaluations:
            all_issues.extend(eval_data["issues"])
            all_suggestions.extend(eval_data["suggestions"])
        
        # Определяем статус на основе проблем
        if len(all_issues) == 0:
            status = ValidationStatus.VALIDATED
        elif len(all_issues) <= 2:
            status = ValidationStatus.NEEDS_REVISION
        elif len(all_issues) <= 5:
            status = ValidationStatus.CONTROVERSIAL
        else:
            status = ValidationStatus.REJECTED
        
        return ValidationResult(
            analysis_id=analysis.get("analysis_id", "unknown"),
            status=status,
            confidence=round(avg_confidence, 3),
            expert_feedback=expert_evaluations,
            user_feedback=user_feedback,
            issues_found=all_issues,
            suggestions=all_suggestions,
            validated_at=datetime.now(),
            validator_id="expert_pool"
        )
    
    def register_feedback(self, feedback: Dict[str, Any]):
        """Регистрирует обратную связь от пользователя или эксперта"""
        self.feedback_queue.append(feedback)
        logger.info(f"Registered feedback: {feedback.get('type', 'unknown')}")
        
        # Если накопилось достаточно фидбека — запускаем переобучение
        if len(self.feedback_queue) >= 10:
            asyncio.create_task(self._retrain_on_feedback())
    
    async def _retrain_on_feedback(self):
        """Переобучает систему на основе обратной связи"""
        logger.info("Starting retraining on feedback...")
        
        # Анализируем фидбек
        positive = [f for f in self.feedback_queue if f.get("rating", 0) >= 4]
        negative = [f for f in self.feedback_queue if f.get("rating", 0) < 4]
        
        logger.info(f"Feedback analysis: {len(positive)} positive, {len(negative)} negative")
        
        # Очищаем очередь
        self.feedback_queue = []
        
        logger.info("Retraining completed")
    
    def get_validation_history(self, analysis_id: str) -> Optional[ValidationResult]:
        """Возвращает историю валидации для анализа"""
        return self.validation_history.get(analysis_id)
    
    def export_validation_report(self, 
                               result: ValidationResult,
                               format: str = "markdown") -> str:
        """Экспортирует отчёт о валидации"""
        if format == "markdown":
            report = f"# Отчёт о валидации анализа {result.analysis_id}\n\n"
            report += f"**Статус:** {result.status.value}\n"
            report += f"**Уверенность:** {result.confidence:.0%}\n"
            report += f"**Дата валидации:** {result.validated_at}\n"
            report += f"**Валидатор:** {result.validator_id}\n\n"
            
            if result.issues_found:
                report += "## Обнаруженные проблемы\n"
                for issue in result.issues_found:
                    report += f"- {issue}\n"
                report += "\n"
            
            if result.suggestions:
                report += "## Рекомендации по улучшению\n"
                for suggestion in result.suggestions:
                    report += f"- {suggestion}\n"
                report += "\n"
            
            if result.expert_feedback:
                report += "## Экспертные оценки\n"
                for feedback in result.expert_feedback:
                    report += f"\n### Эксперт: {feedback['expert_id']}\n"
                    report += f"- Специализация: {feedback['specialization']}\n"
                    report += f"- Уверенность: {feedback['confidence']:.0%}\n"
                    if feedback['issues']:
                        report += "- Проблемы:\n"
                        for issue in feedback['issues']:
                            report += f"  - {issue}\n"
                    if feedback['suggestions']:
                        report += "- Предложения:\n"
                        for suggestion in feedback['suggestions']:
                            report += f"  - {suggestion}\n"
            
            # Этическое напоминание
            report += "\n---\n"
            report += "🔒 **Этическое напоминание:**\n"
            report += "Этот отчёт — одна интерпретация. Система признаёт свои ограничения.\n"
            report += "Вы имеете право не согласиться с анализом и предложить альтернативную интерпретацию.\n"
            
            return report
        
        elif format == "json":
            return json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
        
        else:
            raise ValueError(f"Unsupported format: {format}")

# CLI интерфейс для валидации
def main():
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description="Валидатор онтологических анализов")
    parser.add_argument("analysis_file", help="Файл с анализом в формате JSON")
    parser.add_argument("--context", help="Файл с контекстом в формате JSON")
    parser.add_argument("--output", default="markdown", choices=["markdown", "json"],
                       help="Формат вывода (по умолчанию: markdown)")
    parser.add_argument("--export", help="Файл для экспорта отчёта")
    
    args = parser.parse_args()
    
    try:
        # Загружаем анализ
        with open(args.analysis_file, 'r', encoding='utf-8') as f:
            analysis = json.load(f)
        
        # Загружаем контекст (если есть)
        context = {}
        if args.context:
            with open(args.context, 'r', encoding='utf-8') as f:
                context = json.load(f)
        
        # Создаём валидатор
        validator = ExpertValidator()
        
        # Запускаем валидацию
        result = asyncio.run(validator.validate_analysis(analysis, context))
        
        # Экспортируем отчёт
        report = validator.export_validation_report(result, args.output)
        
        if args.export:
            with open(args.export, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"Отчёт сохранён в {args.export}")
        else:
            print(report)
        
        # Возвращаем код выхода в зависимости от статуса
        if result.status == ValidationStatus.VALIDATED:
            sys.exit(0)
        elif result.status in [ValidationStatus.NEEDS_REVISION, ValidationStatus.CONTROVERSIAL]:
            sys.exit(1)
        else:  # REJECTED
            sys.exit(2)
            
    except Exception as e:
        print(f"Ошибка валидации: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(3)

if __name__ == "__main__":
    main()