-- Инициализация базы данных для онтологического анализатора
-- Версия: 1.0 | Последнее обновление: 2026-01-30

-- Создание расширений
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Таблица пользователей
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица сессий диалога
CREATE TABLE dialogue_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_data JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица анализов текстов
CREATE TABLE text_analyses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID REFERENCES dialogue_sessions(id) ON DELETE SET NULL,
    original_text TEXT NOT NULL,
    analysis_result JSONB NOT NULL,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица обнаруженных путаниц
CREATE TABLE detected_confusions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    analysis_id UUID REFERENCES text_analyses(id) ON DELETE CASCADE,
    confusion_type VARCHAR(50) NOT NULL,
    matched_text TEXT NOT NULL,
    explanation TEXT,
    correction TEXT,
    confidence DECIMAL(3,2),
    entities_involved JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица обратной связи
CREATE TABLE user_feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    analysis_id UUID REFERENCES text_analyses(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    feedback_type VARCHAR(50) NOT NULL, -- 'agree', 'disagree', 'partial'
    comment TEXT,
    suggested_correction TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица академических статей
CREATE TABLE academic_papers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT NOT NULL,
    authors JSONB NOT NULL,
    abstract TEXT,
    url TEXT,
    published_date DATE,
    source VARCHAR(50), -- 'arxiv', 'semantic_scholar', etc.
    keywords JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Таблица путаниц в академических статьях
CREATE TABLE paper_confusions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paper_id UUID REFERENCES academic_papers(id) ON DELETE CASCADE,
    confusion_type VARCHAR(50) NOT NULL,
    matched_text TEXT NOT NULL,
    explanation TEXT,
    confidence DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для производительности
CREATE INDEX idx_text_analyses_user ON text_analyses(user_id);
CREATE INDEX idx_text_analyses_created ON text_analyses(created_at DESC);
CREATE INDEX idx_detected_confusions_analysis ON detected_confusions(analysis_id);
CREATE INDEX idx_user_feedback_analysis ON user_feedback(analysis_id);
CREATE INDEX idx_academic_papers_source ON academic_papers(source);
CREATE INDEX idx_paper_confusions_paper ON paper_confusions(paper_id);

-- Триггеры для обновления updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_dialogue_sessions_updated_at BEFORE UPDATE ON dialogue_sessions
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Представление для статистики
CREATE VIEW analysis_statistics AS
SELECT 
    DATE(created_at) as analysis_date,
    COUNT(*) as total_analyses,
    AVG(confidence_score) as avg_confidence,
    COUNT(DISTINCT user_id) as unique_users
FROM text_analyses
GROUP BY DATE(created_at)
ORDER BY analysis_date DESC;

-- Комментарии для документации
COMMENT ON TABLE users IS 'Пользователи системы';
COMMENT ON TABLE dialogue_sessions IS 'Сессии диалога с системой';
COMMENT ON TABLE text_analyses IS 'Результаты анализа текстов';
COMMENT ON TABLE detected_confusions IS 'Обнаруженные онтологические путаницы';
COMMENT ON TABLE user_feedback IS 'Обратная связь от пользователей';
COMMENT ON TABLE academic_papers IS 'Академические статьи об ИИ';
COMMENT ON TABLE paper_confusions IS 'Путаницы в академических статьях';