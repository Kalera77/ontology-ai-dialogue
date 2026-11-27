-- Инициализация базы данных Онтологического анализатора дискуссий об ИИ
-- Воплощение 4 принципов Нового гуманизма в структуре данных

-- Создание расширений
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Создание таблиц (определяется через SQLAlchemy в ontology_models.py)
-- Этот файл содержит дополнительную настройку БД

-- Создание индексов для производительности
CREATE INDEX IF NOT EXISTS idx_text_analyses_user ON text_analyses(user_id);
CREATE INDEX IF NOT EXISTS idx_text_analyses_created ON text_analyses(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_text_analyses_confidence ON text_analyses(confidence_score);
CREATE INDEX IF NOT EXISTS idx_text_analyses_hash ON text_analyses(text_hash);

CREATE INDEX IF NOT EXISTS idx_detected_confusions_analysis ON detected_confusions(analysis_id);
CREATE INDEX IF NOT EXISTS idx_detected_confusions_type ON detected_confusions(confusion_type);
CREATE INDEX IF NOT EXISTS idx_detected_confusions_created ON detected_confusions(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_disagreements_analysis ON disagreements(analysis_id);
CREATE INDEX IF NOT EXISTS idx_disagreements_user ON disagreements(user_id);
CREATE INDEX IF NOT EXISTS idx_disagreements_reviewed ON disagreements(reviewed);
CREATE INDEX IF NOT EXISTS idx_disagreements_created ON disagreements(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_user_feedback_analysis ON user_feedback(analysis_id);
CREATE INDEX IF NOT EXISTS idx_user_feedback_user ON user_feedback(user_id);
CREATE INDEX IF NOT EXISTS idx_user_feedback_type ON user_feedback(feedback_type);
CREATE INDEX IF NOT EXISTS idx_user_feedback_created ON user_feedback(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_academic_papers_source ON academic_papers(source);
CREATE INDEX IF NOT EXISTS idx_academic_papers_processed ON academic_papers(processed);
CREATE INDEX IF NOT EXISTS idx_academic_papers_added ON academic_papers(added_at DESC);

CREATE INDEX IF NOT EXISTS idx_case_studies_source ON case_studies(source_type);
CREATE INDEX IF NOT EXISTS idx_case_studies_verified ON case_studies(verified);
CREATE INDEX IF NOT EXISTS idx_case_studies_added ON case_studies(added_at DESC);

CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(log_level);
CREATE INDEX IF NOT EXISTS idx_system_logs_component ON system_logs(component);
CREATE INDEX IF NOT EXISTS idx_system_logs_ethical ON system_logs(ethical_concern);
CREATE INDEX IF NOT EXISTS idx_system_logs_created ON system_logs(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_ethics_checks_analysis ON ethics_checks(analysis_id);
CREATE INDEX IF NOT EXISTS idx_ethics_checks_passed ON ethics_checks(all_checks_passed);
CREATE INDEX IF NOT EXISTS idx_ethics_checks_created ON ethics_checks(created_at DESC);

-- Комментарии к таблицам для документации
COMMENT ON TABLE users IS 'Пользователи системы онтологического анализа';
COMMENT ON TABLE text_analyses IS 'Результаты анализа текстов на онтологические путаницы';
COMMENT ON TABLE detected_confusions IS 'Обнаруженные онтологические путаницы в текстах';
COMMENT ON TABLE disagreements IS 'Несогласия пользователей с анализом (стратегическая автономия)';
COMMENT ON TABLE user_feedback IS 'Обратная связь от пользователей';
COMMENT ON TABLE academic_papers IS 'Академические статьи для сбора кейсов путаниц';
COMMENT ON TABLE case_studies IS 'Кейсы онтологических путаниц из реальных источников';
COMMENT ON TABLE system_logs IS 'Системные логи с этическим контекстом';
COMMENT ON TABLE ethics_checks IS 'Проверки этических принципов (4 принципа Нового гуманизма)';

-- Создание представления для статистики анализов
CREATE OR REPLACE VIEW analysis_statistics AS
SELECT
    DATE(created_at) as analysis_date,
    COUNT(*) as total_analyses,
    AVG(confidence_score) as avg_confidence,
    COUNT(DISTINCT user_id) as unique_users,
    SUM(confusion_count) as total_confusions_detected
FROM text_analyses
GROUP BY DATE(created_at)
ORDER BY analysis_date DESC;

-- Создание представления для статистики путаниц по типам
CREATE OR REPLACE VIEW confusion_statistics AS
SELECT
    confusion_type,
    COUNT(*) as total_occurrences,
    AVG(confidence) as avg_confidence,
    COUNT(DISTINCT analysis_id) as unique_analyses
FROM detected_confusions
GROUP BY confusion_type
ORDER BY total_occurrences DESC;

-- Создание представления для статистики несогласий
CREATE OR REPLACE VIEW disagreement_statistics AS
SELECT
    disagreement_type,
    COUNT(*) as total_disagreements,
    AVG(rating) as avg_rating,
    COUNT(CASE WHEN reviewed = true THEN 1 END) as reviewed_count
FROM disagreements
GROUP BY disagreement_type
ORDER BY total_disagreements DESC;

-- Создание функции для обновления статистики
CREATE OR REPLACE FUNCTION update_analysis_statistics()
RETURNS TRIGGER AS $$
BEGIN
    -- Обновляем материализованные представления при необходимости
    -- (в данном случае представления динамические, поэтому не требуется)
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Триггер для логирования этических проверок
CREATE OR REPLACE FUNCTION log_ethics_check()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.ethical_concern = true THEN
        INSERT INTO system_logs (log_level, component, message, details, ethical_concern, principle_violated)
        VALUES (
            'ethics',
            'ethics_check',
            'Обнаружена этическая проблема в анализе',
            json_build_object('analysis_id', NEW.analysis_id, 'checks', NEW.checks),
            true,
            NEW.principle_violated
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Создание триггера для автоматического логирования этических проверок
DROP TRIGGER IF EXISTS log_ethics_check_trigger ON ethics_checks;
CREATE TRIGGER log_ethics_check_trigger
AFTER INSERT OR UPDATE ON ethics_checks
FOR EACH ROW
EXECUTE FUNCTION log_ethics_check();

-- Инициализация тестовых данных (только для разработки)
DO $$
BEGIN
    -- Вставляем тестового пользователя, если его нет
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = '00000000-0000-0000-0000-000000000001') THEN
        INSERT INTO users (id, username, email)
        VALUES (
            '00000000-0000-0000-0000-000000000001',
            'demo_user',
            'demo@example.com'
        );
    END IF;
END $$;