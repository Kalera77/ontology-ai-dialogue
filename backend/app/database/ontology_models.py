"""
SQLAlchemy модели для онтологического анализатора дискуссий об ИИ
Воплощение 4 принципов Нового гуманизма в структуре данных

Версия: 1.0 | Последнее обновление: 2026-02-01
Автор: Валерий Калинин
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    """Модель пользователя системы"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    username = Column(String(100), unique=True)
    email = Column(String(255), unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_active = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Связи
    analyses = relationship("TextAnalysis", back_populates="user")
    disagreements = relationship("Disagreement", back_populates="user")
    feedback = relationship("UserFeedback", back_populates="user")
    
    __table_args__ = (
        Index('idx_user_email', 'email'),
        Index('idx_user_created', 'created_at'),
    )


class TextAnalysis(Base):
    """Модель анализа текста на онтологические путаницы"""
    __tablename__ = "text_analyses"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)  # Может быть анонимным
    session_id = Column(String(100), nullable=True)  # Для анонимных сессий
    
    # Исходные данные
    original_text = Column(Text, nullable=False)
    text_hash = Column(String(64), nullable=False)  # SHA-256 для дедупликации
    
    # Результаты анализа
    analysis_result = Column(JSON, nullable=False)  # Полный результат анализа
    confidence_score = Column(Float, nullable=False)  # Общая уверенность (< 0.95)
    
    # Онтологические уровни
    levels_detected = Column(JSON)  # Список обнаруженных уровней
    primary_level = Column(String(50))  # Основной уровень текста
    
    # Путаницы
    confusion_count = Column(Integer, default=0)
    confusions = Column(JSON)  # Список обнаруженных путаниц
    
    # Запрещённые прыжки
    forbidden_jumps = Column(JSON)  # Список запрещённых прыжков
    ontological_gaps = Column(JSON)  # Онтологические щели
    
    # Философский контекст
    philosophical_basis = Column(String(255))  # Глава из книги (гл.2, 9, 13, 15, 17)
    
    # Метаданные
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processing_time_ms = Column(Integer)
    api_version = Column(String(20), default="1.0")
    
    # Связи
    user = relationship("User", back_populates="analyses")
    detected_confusions = relationship("DetectedConfusion", back_populates="analysis")
    disagreements = relationship("Disagreement", back_populates="analysis")
    feedback = relationship("UserFeedback", back_populates="analysis")
    
    __table_args__ = (
        Index('idx_analysis_user', 'user_id'),
        Index('idx_analysis_created', 'created_at'),
        Index('idx_analysis_hash', 'text_hash'),
        Index('idx_analysis_confidence', 'confidence_score'),
    )


class DetectedConfusion(Base):
    """Модель обнаруженной онтологической путаницы"""
    __tablename__ = "detected_confusions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    analysis_id = Column(String, ForeignKey("text_analyses.id"), nullable=False)
    
    # Тип путаницы
    confusion_type = Column(String(50), nullable=False)  # anthropomorphism, category_error, etc.
    
    # Обнаруженный текст
    matched_text = Column(Text, nullable=False)
    start_pos = Column(Integer)
    end_pos = Column(Integer)
    
    # Анализ
    confidence = Column(Float, nullable=False)
    description = Column(Text)
    explanation = Column(Text)
    
    # Коррекция
    correction = Column(Text)
    alternative_views = Column(JSON)  # Альтернативные интерпретации
    
    # Уязвимость
    vulnerability_type = Column(String(100))  # vanity, professional_deformation, etc.
    power_analysis = Column(Text)  # Анализ выгодополучателей (гл.17)
    
    # Сократические вопросы
    socratic_prompts = Column(JSON)
    
    # Философский контекст
    philosophical_basis = Column(String(100))  # Глава из книги
    chapter_reference = Column(String(50))  # "гл.9", "гл.13", etc.
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связи
    analysis = relationship("TextAnalysis", back_populates="detected_confusions")
    
    __table_args__ = (
        Index('idx_confusion_analysis', 'analysis_id'),
        Index('idx_confusion_type', 'confusion_type'),
        Index('idx_confusion_created', 'created_at'),
    )


class Disagreement(Base):
    """Модель несогласия пользователя с анализом (стратегическая автономия)"""
    __tablename__ = "disagreements"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    analysis_id = Column(String, ForeignKey("text_analyses.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    
    # Суть несогласия
    disagreement_type = Column(String(100))  # formulation, confidence, interpretation, principle
    feedback_text = Column(Text, nullable=False)
    
    # Оценка
    rating = Column(Integer)  # 1-5 шкала
    severity = Column(String(50))  # minor, moderate, major, fundamental
    
    # Метаданные
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed = Column(Boolean, default=False)
    reviewed_at = Column(DateTime(timezone=True))
    reviewer_notes = Column(Text)
    
    # Связи
    analysis = relationship("TextAnalysis", back_populates="disagreements")
    user = relationship("User", back_populates="disagreements")
    
    __table_args__ = (
        Index('idx_disagreement_analysis', 'analysis_id'),
        Index('idx_disagreement_user', 'user_id'),
        Index('idx_disagreement_created', 'created_at'),
        Index('idx_disagreement_reviewed', 'reviewed'),
    )


class UserFeedback(Base):
    """Модель обратной связи от пользователей"""
    __tablename__ = "user_feedback"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    analysis_id = Column(String, ForeignKey("text_analyses.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    
    # Тип фидбека
    feedback_type = Column(String(50), nullable=False)  # accuracy, usefulness, clarity, ethics
    
    # Оценка
    score = Column(Integer, nullable=False)  # 1-5 шкала
    comment = Column(Text)
    
    # Этические аспекты
    ethical_concern = Column(Boolean, default=False)
    ethical_comment = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связи
    analysis = relationship("TextAnalysis", back_populates="feedback")
    user = relationship("User", back_populates="feedback")
    
    __table_args__ = (
        Index('idx_feedback_analysis', 'analysis_id'),
        Index('idx_feedback_user', 'user_id'),
        Index('idx_feedback_type', 'feedback_type'),
        Index('idx_feedback_created', 'created_at'),
    )


class AcademicPaper(Base):
    """Модель академической статьи для сбора кейсов"""
    __tablename__ = "academic_papers"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    # Метаданные статьи
    title = Column(Text, nullable=False)
    authors = Column(JSON)  # Список авторов
    abstract = Column(Text)
    url = Column(String(500))
    published_date = Column(String(50))
    source = Column(String(100))  # arxiv, semantic_scholar, etc.
    keywords = Column(JSON)
    
    # Анализ статьи
    confusions_detected = Column(JSON)  # Обнаруженные путаницы в статье
    analysis_result = Column(JSON)
    confidence = Column(Float)
    
    # Метаданные
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    processed = Column(Boolean, default=False)
    processing_notes = Column(Text)
    
    __table_args__ = (
        Index('idx_paper_source', 'source'),
        Index('idx_paper_processed', 'processed'),
        Index('idx_paper_added', 'added_at'),
    )


class CaseStudy(Base):
    """Модель кейса онтологической путаницы"""
    __tablename__ = "case_studies"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    # Источник кейса
    source_type = Column(String(50), nullable=False)  # academic, media, twitter, policy
    source_name = Column(String(255))
    source_url = Column(String(500))
    publication_date = Column(String(50))
    
    # Текст кейса
    original_text = Column(Text, nullable=False)
    context = Column(Text)  # Контекст кейса
    
    # Анализ кейса
    analysis = Column(JSON, nullable=False)
    confusions = Column(JSON)
    socratic_prompts = Column(JSON)
    
    # Философский контекст
    philosophical_basis = Column(String(255))
    chapter_reference = Column(String(50))
    
    # Метаданные
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    verified = Column(Boolean, default=False)
    verification_notes = Column(Text)
    
    __table_args__ = (
        Index('idx_case_source', 'source_type'),
        Index('idx_case_verified', 'verified'),
        Index('idx_case_added', 'added_at'),
    )


class SystemLog(Base):
    """Модель системных логов с этическим контекстом"""
    __tablename__ = "system_logs"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    # Классификация лога
    log_level = Column(String(20), nullable=False)  # info, warning, error, debug, ethics
    component = Column(String(100), nullable=False)  # analyzer, dialogue, ethics_check
    
    # Сообщение
    message = Column(Text, nullable=False)
    details = Column(JSON)
    
    # Этический контекст
    ethical_concern = Column(Boolean, default=False)
    principle_violated = Column(String(100))  # ontological_humility, strategic_autonomy, etc.
    ethics_check_result = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_log_level', 'log_level'),
        Index('idx_log_component', 'component'),
        Index('idx_log_ethical', 'ethical_concern'),
        Index('idx_log_created', 'created_at'),
    )


class EthicsCheck(Base):
    """Модель проверки этических принципов"""
    __tablename__ = "ethics_checks"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    analysis_id = Column(String, ForeignKey("text_analyses.id"), nullable=True)
    
    # Проверки 4 принципов Нового гуманизма
    checks = Column(JSON, nullable=False)  # Результаты всех проверок
    
    # Онтологическая скромность
    confidence_limited = Column(Boolean)
    alternatives_provided = Column(Boolean)
    
    # Стратегическая автономия
    disagreement_path_available = Column(Boolean)
    alternatives_count = Column(Integer)
    
    # Позиция архитектора
    socratic_questions_included = Column(Boolean)
    questions_count = Column(Integer)
    
    # Экзистенциальная ставка
    humility_marker_present = Column(Boolean)
    error_acknowledgment = Column(Boolean)
    
    # Итог
    all_checks_passed = Column(Boolean, nullable=False)
    failed_checks = Column(JSON)  # Список проваленных проверок
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_ethics_analysis', 'analysis_id'),
        Index('idx_ethics_passed', 'all_checks_passed'),
        Index('idx_ethics_created', 'created_at'),
    )