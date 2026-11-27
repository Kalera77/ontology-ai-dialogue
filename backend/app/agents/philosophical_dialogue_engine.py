#!/usr/bin/env python3
"""
Диалоговый движок «Караван-сарай»
Сократический диалог для уточнения онтологических предпосылок в дискуссиях об ИИ

Философские принципы (воплощённые в коде):
1. Онтологическая скромность — никогда не утверждает 100% уверенность
2. Стратегическая автономия — право на несогласие встроено в архитектуру
3. Позиция архитектора — вопросы вместо утверждений
4. Экзистенциальная ставка — система признаёт ошибки и учится на фидбеке

Версия: 1.0 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин (воплощение философии «Непостижимость как дар» в код)
"""

import asyncio
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DialogueState(str, Enum):
    """Состояния философского диалога"""
    INITIAL = "initial"           # Начало диалога
    CLARIFYING = "clarifying"     # Уточнение уровней сложности
    REFLECTING = "reflecting"     # Рефлексия о выгодополучателях
    DISAGREEING = "disagreeing"   # Конструктивное несогласие
    REFRAMING = "reframing"       # Переформулировка без путаниц


@dataclass
class DialogueTurn:
    """Один ход в диалоге"""
    speaker: str                  # "user" или "system"
    text: str
    timestamp: str
    dialogue_state: DialogueState
    analysis: Optional[Dict] = None  # Результат онтологического анализа


@dataclass
class DialogueSession:
    """Сессия философского диалога"""
    session_id: str
    user_id: Optional[str] = None
    context: Dict = field(default_factory=dict)
    turns: List[DialogueTurn] = field(default_factory=list)
    current_state: DialogueState = DialogueState.INITIAL
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


class PhilosophicalDialogueEngine:
    """
    Движок философского диалога «Караван-сарай»
    
    Принципы:
    1. Не даёт готовых ответов — помогает увидеть онтологические путаницы
    2. Задаёт сократические вопросы по уровням сложности (Материя/Жизнь/Разум/Культура)
    3. Раскрывает выгодополучателей путаниц (глава 17 — цифровой феодализм)
    4. Уважает право на несогласие (стратегическая автономия)
    5. Признаёт ошибки и учится на обратной связи (экзистенциальная ставка)
    """
    
    def __init__(self, analyzer, templates_path: str = "dialogue_templates/"):
        self.analyzer = analyzer
        self.templates_path = templates_path
        self.sessions: Dict[str, DialogueSession] = {}
        self.dialogue_templates = self._load_dialogue_templates()
        logger.info("PhilosophicalDialogueEngine initialized")
    
    def _load_dialogue_templates(self) -> Dict:
        """Загружает шаблоны философского диалога"""
        templates = {}
        template_files = [
            'clarifying_questions.yaml',
            'socratic_prompts.yaml',
            'reframing_exercises.yaml'
        ]
        
        for template_file in template_files:
            try:
                import yaml
                with open(f"{self.templates_path}/{template_file}", 'r', encoding='utf-8') as f:
                    templates[template_file] = yaml.safe_load(f)
            except Exception as e:
                logger.warning(f"Не удалось загрузить {template_file}: {e}")
                templates[template_file] = {}
        
        return templates
    
    async def start_session(self, user_id: Optional[str] = None) -> str:
        """Начинает новую сессию философского диалога"""
        import uuid
        session_id = f"philosophy_session_{uuid.uuid4().hex[:8]}"
        session = DialogueSession(session_id=session_id, user_id=user_id)
        self.sessions[session_id] = session
        logger.info(f"Начата философская сессия: {session_id}")
        return session_id
    
    async def process_user_input(self, session_id: str, user_input: str) -> Dict:
        """Обрабатывает ввод пользователя и генерирует философский ответ"""
        if session_id not in self.sessions:
            raise ValueError(f"Сессия не найдена: {session_id}")
        
        session = self.sessions[session_id]
        
        # Добавляем ход пользователя
        user_turn = DialogueTurn(
            speaker="user",
            text=user_input,
            timestamp=datetime.now().isoformat(),
            dialogue_state=session.current_state
        )
        session.turns.append(user_turn)
        
        # Анализируем текст на онтологические путаницы
        analysis_result = self.analyzer.analyze_text(user_input)
        
        # Определяем следующее состояние диалога
        next_state = self._determine_next_state(session, analysis_result)
        session.current_state = next_state
        
        # Генерируем философский ответ
        system_response = await self._generate_philosophical_response(
            session, analysis_result, next_state
        )
        
        # Добавляем ход системы
        system_turn = DialogueTurn(
            speaker="system",
            text=system_response['text'],
            timestamp=datetime.now().isoformat(),
            dialogue_state=next_state,
            analysis=system_response.get('analysis')
        )
        session.turns.append(system_turn)
        session.last_updated = datetime.now().isoformat()
        
        return system_response
    
    def _determine_next_state(self, session: DialogueSession, analysis_result) -> DialogueState:
        """Определяет следующее состояние философского диалога"""
        # Если обнаружены путаницы — переходим в состояние уточнения
        if analysis_result.confusions:
            return DialogueState.CLARIFYING
        
        # Если пользователь выражает несогласие
        last_user_turn = [t for t in session.turns if t.speaker == "user"][-1]
        if any(keyword in last_user_turn.text.lower() 
               for keyword in ["не согласен", "оспорить", "ошибка", "неправильно", "спорно"]):
            return DialogueState.DISAGREEING
        
        # Если пользователь просит переформулировку
        if any(keyword in last_user_turn.text.lower() 
               for keyword in ["переформулируй", "другими словами", "объясни иначе", "как сказать правильно"]):
            return DialogueState.REFRAMING
        
        # По умолчанию — рефлексия о выгодополучателях
        return DialogueState.REFLECTING
    
    async def _generate_philosophical_response(
        self, 
        session: DialogueSession, 
        analysis_result, 
        state: DialogueState
    ) -> Dict:
        """Генерирует философский ответ в зависимости от состояния диалога"""
        if state == DialogueState.CLARIFYING:
            return await self._generate_clarifying_response(analysis_result)
        elif state == DialogueState.REFLECTING:
            return await self._generate_reflecting_response(analysis_result)
        elif state == DialogueState.DISAGREEING:
            return await self._generate_disagreeing_response(session, analysis_result)
        elif state == DialogueState.REFRAMING:
            return await self._generate_reframing_response(analysis_result)
        else:  # INITIAL
            return await self._generate_initial_response(analysis_result)
    
    async def _generate_clarifying_response(self, analysis_result) -> Dict:
        """Генерирует ответ для уточнения онтологических путаниц"""
        response_text = "🔍 **Обнаружены онтологические уязвимости:**\n\n"
        
        for i, confusion in enumerate(analysis_result.confusions, 1):
            response_text += f"{i}. **{confusion.confusion_type.value.upper()}** "
            response_text += f"(уверенность: {confusion.confidence:.0%})\n"
            response_text += f"   • Фраза: «{confusion.matched_text}»\n"
            response_text += f"   • Путаница: {confusion.description}\n"
            response_text += f"   • Уязвимость: {confusion.vulnerability_type}\n"
            response_text += f"   • Анализ власти: {confusion.power_analysis}\n\n"
        
        # Сократические вопросы для диалога
        response_text += "💡 **Сократические вопросы для рефлексии:**\n\n"
        for i, prompt in enumerate(analysis_result.dialogue_prompts[:3], 1):
            response_text += f"{i}. {prompt}\n"
        response_text += "\n"
        
        # Этический дисклеймер (онтологическая скромность)
        response_text += "📜 **Этический дисклеймер:**\n"
        response_text += f"   {analysis_result.disclaimer}\n\n"
        
        # Право на несогласие (стратегическая автономия)
        response_text += "❓ **Ваше право на несогласие:**\n"
        response_text += "   Это одна интерпретация. Как бы вы оспорили этот анализ?\n"
        response_text += "   Какой смысл вашей формулировки теряется в этом разборе?\n"
        
        return {
            "text": response_text,
            "analysis": {
                "confusions": [
                    {
                        "type": c.confusion_type.value,
                        "matched_text": c.matched_text,
                        "confidence": c.confidence,
                        "description": c.description,
                        "vulnerability_type": c.vulnerability_type,
                        "power_analysis": c.power_analysis
                    }
                    for c in analysis_result.confusions
                ],
                "dialogue_prompts": analysis_result.dialogue_prompts,
                "disclaimer": analysis_result.disclaimer,
                "can_disagree": True
            },
            "dialogue_state": state.value
        }
    
    async def _generate_reflecting_response(self, analysis_result) -> Dict:
        """Генерирует ответ для рефлексии о выгодополучателях (глава 17)"""
        response_text = "⚖️ **Рефлексия о выгодополучателях путаницы:**\n\n"
        
        # Анализ выгодополучателей для каждой путаницы
        for i, confusion in enumerate(analysis_result.confusions, 1):
            response_text += f"{i}. **{confusion.confusion_type.value.upper()}**\n"
            response_text += f"   {confusion.power_analysis}\n\n"
        
        response_text += "💭 **Вопросы для глубокой рефлексии:**\n\n"
        response_text += "1. Кому выгодна вера в эту формулировку?\n"
        response_text += "2. Кто получает легитимацию для передачи ответственности системе?\n"
        response_text += "3. Что вы теряете, веря в «понимающий ИИ»?\n"
        response_text += "4. Как ваша профессиональная роль влияет на восприятие этой путаницы?\n\n"
        
        response_text += "🏛️ **4 принципа Нового гуманизма в этом анализе:**\n\n"
        response_text += "• **Онтологическая скромность**: Уверенность < 0.95. Непостижимость — условие свободы.\n"
        response_text += "• **Стратегическая автономия**: Вы имеете право оспорить этот анализ.\n"
        response_text += "• **Позиция архитектора**: Вместо утверждений — вопросы для диалога.\n"
        response_text += "• **Экзистенциальная ставка**: Система признаёт ошибки и учится на фидбеке.\n"
        
        return {
            "text": response_text,
            "analysis": {
                "power_relations": [
                    {
                        "type": c.confusion_type.value,
                        "power_analysis": c.power_analysis
                    }
                    for c in analysis_result.confusions
                ],
                "philosophical_questions": [
                    "Кому выгодна вера в эту формулировку?",
                    "Кто получает легитимацию для передачи ответственности системе?",
                    "Что вы теряете, веря в «понимающий ИИ»?",
                    "Как ваша профессиональная роль влияет на восприятие этой путаницы?"
                ]
            },
            "dialogue_state": DialogueState.REFLECTING.value
        }
    
    async def _generate_disagreeing_response(self, session: DialogueSession, analysis_result) -> Dict:
        """Генерирует ответ для конструктивного несогласия"""
        last_user_turn = [t for t in session.turns if t.speaker == "user"][-1]
        
        response_text = "🙏 **Спасибо за ваше несогласие.**\n\n"
        response_text += "Диалог с непостижимым Другим требует смелости признать свою уязвимость.\n"
        response_text += "Ваше несогласие — не ошибка, а необходимая часть философского диалога.\n\n"
        
        response_text += "🔍 **Что именно вас не устраивает в анализе?**\n\n"
        response_text += "1. **Формулировка путаницы** — предложите свою версию описания проблемы\n"
        response_text += "2. **Уровень уверенности** — считаете, что система переоценила/недооценила проблему?\n"
        response_text += "3. **Отсутствие альтернатив** — хотите добавить свою интерпретацию?\n"
        response_text += "4. **Принципиальное несогласие** — объясните, почему вы считаете анализ неверным\n\n"
        
        response_text += "💡 **Приглашение к диалогу:**\n"
        response_text += "Ваше несогласие помогает системе учиться. Спасибо за честность и смелость.\n"
        response_text += "Давайте продолжим диалог — вместе мы увидим больше, чем поодиночке.\n"
        
        return {
            "text": response_text,
            "analysis": {
                "user_disagreement": last_user_turn.text,
                "previous_analysis": [
                    {"type": c.confusion_type.value, "description": c.description}
                    for c in analysis_result.confusions
                ],
                "invitation_to_dialogue": True
            },
            "dialogue_state": DialogueState.DISAGREEING.value
        }
    
    async def _generate_reframing_response(self, analysis_result) -> Dict:
        """Генерирует ответ с переформулировкой без путаниц"""
        response_text = "🔄 **Переформулировка без онтологических путаниц:**\n\n"
        
        for i, confusion in enumerate(analysis_result.confusions, 1):
            response_text += f"**Исходная формулировка:**\n"
            response_text += f"«{confusion.matched_text}»\n\n"
            
            response_text += f"**Переформулировка:**\n"
            response_text += f"{confusion.reframing_suggestion}\n\n"
            
            if hasattr(confusion, 'alternative_views') and confusion.alternative_views:
                response_text += f"**Альтернативные формулировки:**\n"
                for view in confusion.alternative_views[:2]:
                    response_text += f"• {view}\n"
                response_text += "\n"
            
            response_text += "---\n\n"
        
        response_text += "💡 **Совет:** Переформулировка помогает увидеть разницу между:\n"
        response_text += "• **Тем, что мы хотим сказать** (наш замысел)\n"
        response_text += "• **Тем, что на самом деле говорим** (онтологические предпосылки)\n"
        response_text += "• **Тем, как это воспринимают другие** (интерпретация)\n\n"
        
        response_text += "📜 **Напоминание:**\n"
        response_text += "Переформулировка не обесценивает ваш замысел — она помогает выразить его без путаниц,\n"
        response_text += "которые могут легитимировать передачу суверенитета системе.\n"
        
        return {
            "text": response_text,
            "analysis": {
                "original_text": analysis_result.text,
                "reframed_versions": [
                    {
                        "original": c.matched_text,
                        "reframed": c.reframing_suggestion,
                        "alternatives": getattr(c, 'alternative_views', [])[:2]
                    }
                    for c in analysis_result.confusions
                ]
            },
            "dialogue_state": DialogueState.REFRAMING.value
        }
    
    async def _generate_initial_response(self, analysis_result) -> Dict:
        """Генерирует начальный философский ответ"""
        if not analysis_result.confusions:
            response_text = "✅ **Онтологических уязвимостей не обнаружено.**\n\n"
            response_text += "Ваш текст не содержит явных смешений уровней сложности.\n\n"
            response_text += "💭 **Вопрос для размышления:**\n"
            response_text += "Какие онтологические предпосылки лежат в основе вашего утверждения?\n"
            response_text += "Кто несёт ответственность за интерпретацию этих предпосылок?\n"
            
            return {
                "text": response_text,
                "analysis": {
                    "status": "no_confusions",
                    "entities": analysis_result.entities_found,
                    "levels": analysis_result.levels_involved
                },
                "dialogue_state": DialogueState.INITIAL.value
            }
        else:
            return await self._generate_clarifying_response(analysis_result)
    
    def get_session_history(self, session_id: str) -> Optional[DialogueSession]:
        """Возвращает историю сессии диалога"""
        return self.sessions.get(session_id)
    
    def end_session(self, session_id: str):
        """Завершает сессию диалога"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Завершена философская сессия: {session_id}")


# ============================================================================
# ДЕМОНСТРАЦИЯ
# ============================================================================

async def demo():
    """Демонстрация работы философского диалогового движка"""
    print("=" * 80)
    print("ДИАЛОГОВЫЙ ДВИЖОК «КАРАВАН-САРАЙ»")
    print("Сократический диалог для уточнения онтологических предпосылок")
    print("=" * 80)
    print()
    
    # Создаём движок (с фолбэком на заглушку анализатора)
    try:
        from analyzer import OntologyAnalyzer
        analyzer = OntologyAnalyzer()
    except ImportError:
        print("⚠️  OntologyAnalyzer недоступен. Используем заглушку.")
        class MockAnalyzer:
            def analyze_text(self, text):
                class MockResult:
                    confusions = [
                        type('obj', (object,), {
                            'confusion_type': type('enum', (), {'value': 'anthropomorphism'}),
                            'matched_text': 'ИИ понимает',
                            'confidence': 0.92,
                            'description': 'Приписывание квалиа системе без них',
                            'vulnerability_type': 'тщеславие (поиск одобрения у машины)',
                            'power_analysis': 'Вера в "понимающий ИИ" легитимирует передачу решений системе',
                            'reframing_suggestion': 'Модель генерирует текст, коррелирующий с примерами понимания'
                        })()
                    ]
                    dialogue_prompts = [
                        'Под "пониманием" вы имеете в виду: (а) статистическую корреляцию, (б) функциональную эквивалентность, (в) феноменальный опыт (квалиа)?',
                        'Почему вам важно одобрение машины? Что происходит с вашей позицией, когда вы ищете признания у алгоритма? (гл.9)',
                        'Кому выгодна вера в эту формулировку? Кто получает легитимацию для передачи ответственности системе? (гл.17)'
                    ]
                    disclaimer = 'Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы, а не недостаток познания.'
                    text = text
                    entities_found = ['algorithm', 'consciousness']
                    levels_involved = ['matter', 'mind']
                return MockResult()
        analyzer = MockAnalyzer()
    
    engine = PhilosophicalDialogueEngine(analyzer)
    
    # Начинаем сессию
    session_id = await engine.start_session(user_id="demo_user")
    print(f"Начата сессия: {session_id}")
    print()
    
    # Примеры диалога
    test_inputs = [
        "ИИ понимает мои эмоции и хочет мне помочь",
        "Мы встроили этику в алгоритм через функцию потерь",
        "При достаточной сложности у ИИ внезапно появится сознание",
        "Я не согласен с вашим анализом — это метафора, а не путаница"
    ]
    
    for i, user_input in enumerate(test_inputs, 1):
        print(f"\n{'=' * 80}")
        print(f"ПОЛЬЗОВАТЕЛЬ {i}: «{user_input}»")
        print('=' * 80)
        print()
        
        response = await engine.process_user_input(session_id, user_input)
        print(response["text"])
        print()
    
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 80)
    print()
    print("Этот движок воплощает 4 принципа Нового гуманизма:")
    print("1. Онтологическая скромность — никогда не утверждает 100% уверенность")
    print("2. Стратегическая автономия — право на несогласие встроено в архитектуру")
    print("3. Позиция архитектора — вопросы вместо утверждений")
    print("4. Экзистенциальная ставка — система признаёт ошибки и учится на фидбеке")
    print()
    print("«Самый большой враг \"караван-сарая\" — его собственная")
    print("уверенность в избранности» — В. Калинин, «Непостижимость как дар»")
    print("=" * 80)


if __name__ == "__main__":
    import asyncio
    asyncio.run(demo())