-- Create tables: questions and answers without the website column
CREATE TABLE questions (
    question_id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_text TEXT NOT NULL UNIQUE,
    question_type TEXT NOT NULL
);

CREATE TABLE answers (
    answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL,
    answer_text TEXT NOT NULL,
    answer_key TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(question_id)
);

-- Indexes for optimized queries
CREATE INDEX idx_question_text ON questions(question_text);
CREATE INDEX idx_answer_text ON answers(answer_text);
CREATE INDEX idx_answers_question_id_answer_text ON answers(question_id, answer_text);
