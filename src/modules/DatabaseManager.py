import sqlite3
import logging
import os
from typing import Optional, Dict, List, Any
from contextlib import contextmanager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_file: str):
        self.db_file = db_file
        self._force_create_schema()
        self._verify_schema()

    def _force_create_schema(self) -> None:
        """Force-create new schema and handle legacy databases"""
        with self._get_connection() as conn:
            conn.executescript('''
                DROP TABLE IF EXISTS questions;
                DROP TABLE IF EXISTS answers;

                CREATE TABLE questions (
                    question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_key TEXT UNIQUE NOT NULL,
                    question_text TEXT NOT NULL,
                    question_type TEXT NOT NULL,
                    site_type TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE answers (
                    answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id INTEGER NOT NULL,
                    answer_text TEXT NOT NULL,
                    answer_key TEXT NOT NULL,
                    FOREIGN KEY(question_id) REFERENCES questions(question_id),
                    UNIQUE(question_id, answer_key)
                );
            ''')
        logger.info("Database schema force-created successfully")

    def _verify_schema(self) -> None:
        """Verify critical columns exist"""
        required_columns = {
            'questions': ['question_key', 'question_text', 'question_type', 'site_type'],
            'answers': ['answer_text', 'answer_key']
        }

        with self._get_connection() as conn:
            c = conn.cursor()
            for table, columns in required_columns.items():
                c.execute(f"PRAGMA table_info({table})")
                existing_columns = [col[1] for col in c.fetchall()]
                for col in columns:
                    if col not in existing_columns:
                        os.remove(self.db_file)
                        raise RuntimeError(
                            f"Critical column {col} missing in {table}. "
                            f"Deleted corrupted database {self.db_file}. "
                            "Please restart the application."
                        )

    @contextmanager
    def _get_connection(self):
        """Connection context manager with automatic cleanup"""
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def insert_cpxresearch(self, survey_data: Dict[str, Any]) -> bool:
        """Insert CPX Research survey data with atomic transaction"""
        return self._insert_survey_data(survey_data, 'cpxresearch')

    def _insert_survey_data(self, survey_data: Dict[str, Any], site_type: str) -> bool:
        """Generic survey data insertion method with validation"""
        required_keys = {'question_key', 'question_text', 'question_type', 'answers'}
        if not all(key in survey_data for key in required_keys):
            logger.error("Missing required survey data keys")
            return False

        try:
            with self._get_connection() as conn:
                c = conn.cursor()

                # Question insertion
                c.execute('''
                    INSERT INTO questions (
                        question_key,
                        question_text,
                        question_type,
                        site_type
                    ) VALUES (?, ?, ?, ?)
                    ON CONFLICT(question_key) DO UPDATE SET
                        question_text = excluded.question_text,
                        question_type = excluded.question_type
                ''', (
                    survey_data['question_key'],
                    survey_data['question_text'].strip(),
                    survey_data['question_type'].strip(),
                    site_type
                ))

                # Get question ID
                question_id = c.lastrowid or c.execute(
                    'SELECT question_id FROM questions WHERE question_key = ?',
                    (survey_data['question_key'],)
                ).fetchone()[0]

                # Answer insertion
                answer_data = [
                    (question_id, ans['text'].strip(), ans['key'].strip())
                    for ans in survey_data['answers']
                    if 'text' in ans and 'key' in ans
                ]

                if not answer_data:
                    logger.error("No valid answers found")
                    return False

                c.executemany('''
                    INSERT INTO answers (
                        question_id,
                        answer_text,
                        answer_key
                    ) VALUES (?, ?, ?)
                    ON CONFLICT(question_id, answer_key) DO UPDATE SET
                        answer_text = excluded.answer_text
                ''', answer_data)

                return True

        except sqlite3.Error as e:
            logger.error(f"Database operation failed: {e}")
            return False

    def get_question_by_key(self, question_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve complete question details with answers"""
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    SELECT q.*, a.answer_text, a.answer_key
                    FROM questions q
                    LEFT JOIN answers a ON q.question_id = a.question_id
                    WHERE q.question_key = ?
                ''', (question_key,))

                rows = c.fetchall()
                return self._format_question_result(rows)

        except sqlite3.Error as e:
            logger.error(f"Query failed: {e}")
            return None

    def _format_question_result(self, rows: List[sqlite3.Row]) -> Optional[Dict[str, Any]]:
        """Format raw database rows into question structure"""
        if not rows:
            return None

        question = dict(rows[0])
        question['answers'] = [
            {'text': row['answer_text'], 'key': row['answer_key']}
            for row in rows if row['answer_text']
        ]
        return question

    def question_exists(self, question_key: str) -> bool:
        """Check for existing question entry with error handling"""
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    SELECT 1 FROM questions
                    WHERE question_key = ?
                    LIMIT 1
                ''', (question_key,))
                return bool(c.fetchone())
        except sqlite3.Error as e:
            logger.error(f"Existence check failed: {e}")
            return False
