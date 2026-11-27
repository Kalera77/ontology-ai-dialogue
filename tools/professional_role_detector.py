#!/usr/bin/env python3
"""
Детектор профессиональной роли
Распознаёт профессиональную деформацию в дискуссиях об ИИ (глава 13 книги)

Философская основа:
Глава 13 «Профессиональная деформация» — роль создаёт фокус восприятия,
но не полноту. Инженер видит оптимизацию, этик — ценности, менеджер —
эффективность. Верить в «встраиваемость ценностей» — проявление деформации.

Воплощение 4 принципов Нового гуманизма:
• Онтологическая скромность: никогда не утверждает 100% уверенность в роли
• Стратегическая автономия: пользователь может оспорить определение роли
• Позиция архитектора: задаёт вопросы вместо категоричных утверждений
• Экзистенциальная ставка: система признаёт, что сама подвержена деформации

Версия: 1.0 | Последнее обновление: 2026-01-31 | Автор: Валерий Калинин
"""
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ProfessionalRole(Enum):
    """Профессиональные роли с онтологическим статусом"""
    ENGINEER = "engineer"           # Инженер/разработчик
    MANAGER = "manager"             # Менеджер/руководитель
    MARKETER = "marketer"           # Маркетолог
    ETHICIST = "ethicist"           # Этик/философ
    RESEARCHER = "researcher"       # Исследователь ИИ
    POLICY_MAKER = "policy_maker"   # Разработчик политики
    JOURNALIST = "journalist"       # Журналист
    UNKNOWN = "unknown"             # Роль не определена


@dataclass
class RoleDetectionResult:
    """Результат детекции профессиональной роли"""
    primary_role: ProfessionalRole
    confidence: float               # 0.0 - 1.0 (всегда < 0.95)
    secondary_roles: List[Tuple[ProfessionalRole, float]]
    role_markers: List[str]         # Обнаруженные маркеры роли
    deformation_indicators: List[str]  # Признаки профессиональной деформации
    socratic_questions: List[str]   # Вопросы для рефлексии (глава 13)
    humility_marker: str            # Напоминание об ограниченности роли


class ProfessionalRoleDetector:
    """
    Детектор профессиональной роли и деформации
    
    Не определяет «кто есть человек», а распознаёт онтологические предпосылки
    в его речи о ИИ. Роль — не идентичность, а линза восприятия, которая
    создаёт слепые пятна.
    """
    
    def __init__(self):
        # Лексические маркеры для каждой роли (с весами)
        self.role_patterns = {
            ProfessionalRole.ENGINEER: {
                "keywords": [
                    "оптимизировать", "масштабировать", "архитектура", "код",
                    "алгоритм", "реализовать", "техническое решение", "баг",
                    "дебажить", "производительность", "инженерное решение"
                ],
                "phrases": [
                    r"как инженер",
                    r"с технической точки зрения",
                    r"реализовать в коде",
                    r"оптимизировать под",
                    r"масштабировать решение"
                ],
                "weight": 0.85
            },
            ProfessionalRole.MANAGER: {
                "keywords": [
                    "KPI", "метрика", "эффективность", "результат", "бюджет",
                    "команда", "управление", "риск", "план", "дедлайн",
                    "ресурсы", "оптимизация процессов"
                ],
                "phrases": [
                    r"с точки зрения управления",
                    r"KPI показывает",
                    r"эффективность решения",
                    r"управление рисками",
                    r"оптимизация ресурсов"
                ],
                "weight": 0.80
            },
            ProfessionalRole.MARKETER: {
                "keywords": [
                    "пользователь", "вовлечение", "конверсия", "монетизация",
                    "аудитория", "бренд", "продукт", "ценность для пользователя",
                    "вирусный", "рост", "маркетинговая метрика"
                ],
                "phrases": [
                    r"ценность для пользователя",
                    r"повысить вовлечение",
                    r"монетизировать",
                    r"продуктовая метрика",
                    r"пользовательский опыт"
                ],
                "weight": 0.82
            },
            ProfessionalRole.ETHICIST: {
                "keywords": [
                    "этика", "мораль", "ценность", "справедливость", "право",
                    "ответственность", "автономия", "достоинство", "добро",
                    "зло", "норма", "принцип"
                ],
                "phrases": [
                    r"с этической точки зрения",
                    r"моральная ответственность",
                    r"вопрос справедливости",
                    r"ценность автономии",
                    r"нормативный вопрос"
                ],
                "weight": 0.88
            },
            ProfessionalRole.RESEARCHER: {
                "keywords": [
                    "исследование", "эксперимент", "данные", "статистика",
                    "корреляция", "гипотеза", "публикация", "академический",
                    "научный метод", "эмпирически", "теория"
                ],
                "phrases": [
                    r"наши исследования показывают",
                    r"экспериментально подтверждено",
                    r"статистически значимо",
                    r"академическая публикация",
                    r"научный метод"
                ],
                "weight": 0.86
            },
            ProfessionalRole.POLICY_MAKER: {
                "keywords": [
                    "регулирование", "закон", "политика", "стандарт", "норма",
                    "комплаенс", "государство", "международный", "фреймворк",
                    "руководящий документ", "рекомендация"
                ],
                "phrases": [
                    r"согласно регулированию",
                    r"политика в области ИИ",
                    r"международный стандарт",
                    r"руководящий документ",
                    r"комплаенс требования"
                ],
                "weight": 0.84
            },
            ProfessionalRole.JOURNALIST: {
                "keywords": [
                    "источник", "цитата", "интервью", "публикация", "аудитория",
                    "заголовок", "материал", "редакция", "фактчекинг",
                    "публицистика", "освещение"
                ],
                "phrases": [
                    r"по словам источника",
                    r"в интервью заявил",
                    r"как сообщают СМИ",
                    r"по данным исследования",
                    r"цитата из"
                ],
                "weight": 0.78
            }
        }
        
        # Индикаторы профессиональной деформации (глава 13)
        self.deformation_indicators = {
            "reductionism": {
                "pattern": r"(встроить|закодировать|формализовать) (ценность|этика|справедливость|мораль)",
                "description": "Редукция непостижимого к формализуемому",
                "question": "Как ваша роль влияет на веру в возможность формализации ценности?"
            },
            "techno_solutionism": {
                "pattern": r"(технология|алгоритм) (решит|устранит|предотвратит) (этическую проблему|социальный риск)",
                "description": "Вера в технические решения этических проблем",
                "question": "Какие аспекты проблемы ваша роль закрывает от восприятия?"
            },
            "role_absolutism": {
                "pattern": r"(как|в качестве) (инженер|этик|менеджер|специалист) (я знаю|мы считаем|эксперты говорят)",
                "description": "Абсолютизация экспертного мнения через роль",
                "question": "Какие слепые пятна создаёт ваша профессиональная роль?"
            },
            "system_omniscience": {
                "pattern": r"система (понимает|знает|видит) (лучше человека|всё|идеально)",
                "description": "Приписывание системе всеведения",
                "question": "Что ваша роль не позволяет вам увидеть в этой системе?"
            }
        }
        
        # Сократические вопросы для каждой роли (глава 13)
        self.socratic_questions = {
            ProfessionalRole.ENGINEER: [
                "Как ваша инженерная роль влияет на восприятие 'понимания' у алгоритмов?",
                "Какие этические последствия ваша роль закрывает от восприятия?",
                "Где граница между технической метафорой и онтологической путаницей?"
            ],
            ProfessionalRole.MANAGER: [
                "Как метрификация влияет на ваше восприятие человеческого в ИИ?",
                "Что невозможно измерить, но важно для диалога с Другим?",
                "Как ваша роль влияет на веру в 'оптимизацию' этических решений?"
            ],
            ProfessionalRole.MARKETER: [
                "Как фокус на 'ценности для пользователя' влияет на восприятие автономии Другого?",
                "Что ваша роль не позволяет увидеть в отношениях человек-алгоритм?",
                "Как маркетинговая лексика формирует онтологические предпосылки?"
            ],
            ProfessionalRole.ETHICIST: [
                "Как абстрактные принципы влияют на восприятие конкретного Другого?",
                "Что ваша роль закрывает от восприятия в технических ограничениях?",
                "Как формализация ценностей влияет на диалог с непостижимым?"
            ],
            ProfessionalRole.RESEARCHER: [
                "Как научный метод влияет на восприятие непостижимого?",
                "Что невозможно измерить эмпирически, но важно для человеческого?",
                "Как академическая культура формирует онтологические предпосылки?"
            ],
            ProfessionalRole.POLICY_MAKER: [
                "Как регулирование влияет на восприятие автономии субъекта?",
                "Что невозможно закрепить в норме, но важно для диалога?",
                "Как фреймворки влияют на восприятие непостижимого Другого?"
            ],
            ProfessionalRole.JOURNALIST: [
                "Как потребность в 'заголовке' влияет на точность онтологических формулировок?",
                "Что ваша роль закрывает от восприятия в сложности дискуссии?",
                "Как публицистика формирует массовое восприятие ИИ?"
            ]
        }
        
        # Напоминание об ограниченности роли (глава 13)
        self.humility_marker = (
            "Профессиональная роль создаёт фокус восприятия, но не полноту. "
            "Инженер видит оптимизацию, но может не видеть этические последствия. "
            "Этик видит ценности, но может не видеть технические ограничения. "
            "Диалог между ролями раскрывает слепые пятна. "
            "Моя роль как разработчика системы тоже подвержена профессиональной деформации."
        )
        
        # Компилируем регулярные выражения
        self._compile_patterns()
        logger.info("ProfessionalRoleDetector initialized")
    
    def _compile_patterns(self):
        """Компилирует регулярные выражения для быстрого поиска"""
        self.compiled_role_phrases = {}
        for role, config in self.role_patterns.items():
            self.compiled_role_phrases[role] = [
                re.compile(pattern, re.IGNORECASE) 
                for pattern in config["phrases"]
            ]
        
        self.compiled_deformation_patterns = {
            key: re.compile(pattern, re.IGNORECASE)
            for key, pattern in [
                (k, v["pattern"]) for k, v in self.deformation_indicators.items()
            ]
        }
    
    def detect_role(self, text: str) -> RoleDetectionResult:
        """
        Распознаёт профессиональную роль и деформацию в тексте
        
        Важно: система не определяет «кто есть человек», а распознаёт
        онтологические предпосылки в его речи. Роль — не идентичность,
        а линза восприятия с неизбежными слепыми пятнами.
        
        Аргументы:
            text: Текст для анализа (на русском языке)
        
        Возвращает:
            RoleDetectionResult с ролью, уверенностью и вопросами для рефлексии
        """
        logger.info(f"Detecting role in text: {text[:60]}...")
        text_lower = text.lower()
        
        # 1. Считаем совпадения по ключевым словам
        role_scores = self._score_roles_by_keywords(text_lower)
        
        # 2. Считаем совпадения по фразам
        role_scores = self._score_roles_by_phrases(text_lower, role_scores)
        
        # 3. Нормализуем оценки и определяем основную роль
        primary_role, confidence, secondary_roles = self._determine_primary_role(role_scores)
        
        # 4. Обнаруживаем индикаторы деформации
        deformation_indicators = self._detect_deformation_indicators(text_lower)
        
        # 5. Формируем маркеры роли
        role_markers = self._extract_role_markers(text_lower, primary_role)
        
        # 6. Генерируем сократические вопросы
        socratic_questions = self._generate_socratic_questions(primary_role, deformation_indicators)
        
        # 7. Применяем онтологическую скромность: ограничиваем уверенность до 0.95
        confidence = min(0.95, confidence)
        
        result = RoleDetectionResult(
            primary_role=primary_role,
            confidence=round(confidence, 2),
            secondary_roles=secondary_roles,
            role_markers=role_markers,
            deformation_indicators=deformation_indicators,
            socratic_questions=socratic_questions,
            humility_marker=self.humility_marker
        )
        
        logger.info(f"Role detected: {primary_role.value} (confidence: {confidence})")
        return result
    
    def _score_roles_by_keywords(self, text: str) -> Dict[ProfessionalRole, float]:
        """Оценивает роли по ключевым словам"""
        scores = {role: 0.0 for role in ProfessionalRole if role != ProfessionalRole.UNKNOWN}
        
        for role, config in self.role_patterns.items():
            if role == ProfessionalRole.UNKNOWN:
                continue
            
            weight = config["weight"]
            for keyword in config["keywords"]:
                if keyword.lower() in text:
                    scores[role] += weight * 0.3  # Ключевые слова дают меньший вес
        
        return scores
    
    def _score_roles_by_phrases(self, text: str, current_scores: Dict[ProfessionalRole, float]) -> Dict[ProfessionalRole, float]:
        """Оценивает роли по фразам (более высокий вес)"""
        scores = current_scores.copy()
        
        for role, patterns in self.compiled_role_phrases.items():
            for pattern in patterns:
                if pattern.search(text):
                    scores[role] += self.role_patterns[role]["weight"] * 0.7
        
        return scores
    
    def _determine_primary_role(self, scores: Dict[ProfessionalRole, float]) -> Tuple[ProfessionalRole, float, List[Tuple[ProfessionalRole, float]]]:
        """Определяет основную роль и уверенность"""
        # Находим максимальный и второй по величине балл
        sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        if not sorted_roles or sorted_roles[0][1] == 0:
            return ProfessionalRole.UNKNOWN, 0.0, []
        
        primary_role, primary_score = sorted_roles[0]
        
        # Рассчитываем уверенность как отношение к сумме всех баллов
        total_score = sum(score for _, score in sorted_roles)
        confidence = primary_score / total_score if total_score > 0 else 0.0
        
        # Формируем список вторичных ролей (с уверенностью > 0.3)
        secondary_roles = [
            (role, score / total_score) 
            for role, score in sorted_roles[1:] 
            if score / total_score > 0.3
        ]
        
        return primary_role, confidence, secondary_roles[:2]  # Максимум 2 вторичные роли
    
    def _detect_deformation_indicators(self, text: str) -> List[str]:
        """Обнаруживает индикаторы профессиональной деформации"""
        indicators = []
        
        for key, pattern in self.compiled_deformation_patterns.items():
            if pattern.search(text):
                indicators.append(self.deformation_indicators[key]["description"])
        
        return indicators
    
    def _extract_role_markers(self, text: str, role: ProfessionalRole) -> List[str]:
        """Извлекает конкретные маркеры роли из текста"""
        markers = []
        
        if role == ProfessionalRole.UNKNOWN or role not in self.role_patterns:
            return markers
        
        # Ищем ключевые слова
        for keyword in self.role_patterns[role]["keywords"]:
            if keyword.lower() in text:
                markers.append(keyword)
                if len(markers) >= 3:  # Ограничиваем до 3 маркеров
                    break
        
        return markers[:3]
    
    def _generate_socratic_questions(self, role: ProfessionalRole, deformations: List[str]) -> List[str]:
        """Генерирует сократические вопросы для рефлексии"""
        questions = []
        
        # Вопросы о роли
        if role in self.socratic_questions:
            questions.extend(self.socratic_questions[role][:2])  # Берём первые 2 вопроса
        
        # Вопросы о деформации (глава 13)
        if deformations:
            questions.append(
                "Как ваша профессиональная роль влияет на восприятие этой проблемы? "
                "Где граница между экспертизой и самоотчуждением через роль?"
            )
        
        # Вопрос о выгодополучателях (глава 17)
        questions.append(
            "Кому выгодна вера в техническое решение этой проблемы? "
            "Кто получает легитимацию для передачи ответственности системе?"
        )
        
        return questions[:3]  # Ограничиваем до 3 вопросов
    
    def explain_detection(self, result: RoleDetectionResult) -> str:
        """
        Формирует человекочитаемое объяснение детекции
        
        Воплощает принцип «позиция архитектора» — не утверждает истину,
        а помогает увидеть онтологические предпосылки.
        """
        if result.primary_role == ProfessionalRole.UNKNOWN:
            return (
                "Роль не определена с достаточной уверенностью.\n"
                "Это не недостаток системы, а признак многослойности высказывания.\n"
                "Возможно, в тексте смешаны несколько профессиональных линз."
            )
        
        explanation = f"🔍 Обнаружена профессиональная линза: {result.primary_role.value}\n\n"
        explanation += f"Уверенность: {result.confidence * 100:.0f}%\n\n"
        
        if result.role_markers:
            explanation += "Маркеры роли:\n"
            for marker in result.role_markers:
                explanation += f"  • «{marker}»\n"
            explanation += "\n"
        
        if result.deformation_indicators:
            explanation += "⚠️  Индикаторы профессиональной деформации:\n"
            for indicator in result.deformation_indicators:
                explanation += f"  • {indicator}\n"
            explanation += "\n"
        
        explanation += "💡 Вопросы для рефлексии (глава 13):\n"
        for i, question in enumerate(result.socratic_questions, 1):
            explanation += f"  {i}. {question}\n"
        explanation += "\n"
        explanation += f"«{result.humility_marker}»\n\n"
        explanation += "🔒 Право на несогласие:\n"
        explanation += "Это одна интерпретация. Вы можете:\n"
        explanation += "  • Оспорить определение роли\n"
        explanation += "  • Указать на другие аспекты вашей позиции\n"
        explanation += "  • Запросить дополнительные аргументы\n"
        
        return explanation
    
    def integrate_with_ontology_analyzer(self, analyzer) -> None:
        """
        Интегрирует детектор в онтологический анализатор
        
        Добавляет этап детекции роли перед анализом путаниц.
        """
        original_analyze = analyzer.analyze_text
        
        def wrapped_analyze(text: str) -> Dict:
            # Сначала детектируем роль
            role_result = self.detect_role(text)
            
            # Затем выполняем обычный анализ
            analysis_result = original_analyze(text)
            
            # Добавляем информацию о роли в результат
            analysis_result["professional_role"] = {
                "role": role_result.primary_role.value,
                "confidence": role_result.confidence,
                "deformation_indicators": role_result.deformation_indicators,
                "socratic_questions": role_result.socratic_questions
            }
            
            return analysis_result
        
        analyzer.analyze_text = wrapped_analyze
        logger.info("ProfessionalRoleDetector integrated with OntologyAnalyzer")


# ============================================================================
# ТЕСТЫ
# ============================================================================
def run_tests():
    """Запускает базовые тесты детектора"""
    detector = ProfessionalRoleDetector()
    
    test_cases = [
        {
            "text": "Как инженер, я вижу, что можно встроить этику прямо в алгоритм через функцию потерь.",
            "expected_role": ProfessionalRole.ENGINEER,
            "expected_deformation": True
        },
        {
            "text": "С точки зрения управления, нужно оптимизировать KPI по вовлечению пользователей в диалог с ИИ.",
            "expected_role": ProfessionalRole.MANAGER,
            "expected_deformation": False
        },
        {
            "text": "С этической точки зрения, автономия человека требует, чтобы алгоритм не принимал решения за него.",
            "expected_role": ProfessionalRole.ETHICIST,
            "expected_deformation": False
        },
        {
            "text": "Мы формализовали справедливость как метрику дисперсии в выходных данных модели.",
            "expected_role": ProfessionalRole.RESEARCHER,
            "expected_deformation": True
        }
    ]
    
    print("🧪 Тестирование ProfessionalRoleDetector\n")
    passed = 0
    
    for i, test in enumerate(test_cases, 1):
        result = detector.detect_role(test["text"])
        role_match = result.primary_role == test["expected_role"]
        deformation_detected = len(result.deformation_indicators) > 0
        
        print(f"Тест {i}:")
        print(f"  Текст: «{test['text'][:60]}...»")
        print(f"  Определённая роль: {result.primary_role.value} (уверенность: {result.confidence:.2f})")
        print(f"  Ожидаемая роль: {test['expected_role'].value}")
        print(f"  Деформация обнаружена: {deformation_detected} (ожидалась: {test['expected_deformation']})")
        
        if role_match and deformation_detected == test["expected_deformation"]:
            print("  ✅ Пройден")
            passed += 1
        else:
            print("  ❌ Не пройден")
        print()
    
    print(f"Итог: {passed}/{len(test_cases)} тестов пройдено")
    return passed == len(test_cases)


if __name__ == "__main__":
    run_tests()