
import sqlite3
from pathlib import Path

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "promptcraft.db"

# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==========================================
# 1. INITIALIZE DATABASE
# ==========================================

def initialize_database():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                prompt_text TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id INTEGER NOT NULL,
                version_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                prompt_text TEXT NOT NULL,
                category TEXT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (prompt_id)
                    REFERENCES prompts(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ==========================================
# 2. SAVE NEW PROMPT
# ==========================================

def save_prompt(title, prompt_text, category="General"):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO prompts (title, prompt_text, category)
            VALUES (?, ?, ?)
        """, (title, prompt_text, category))

        connection.commit()

        return True

    finally:
        connection.close()


# ==========================================
# 3. GET ALL PROMPTS
# ==========================================

def get_all_prompts():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM prompts
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# ==========================================
# 4. SEARCH PROMPTS
# ==========================================

def search_prompts(keyword):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM prompts
            WHERE title LIKE ? OR prompt_text LIKE ? OR category LIKE ?
            ORDER BY created_at DESC
        """, ('%' + keyword + '%', '%' + keyword + '%', '%' + keyword + '%'))

        return cursor.fetchall()

    finally:
        connection.close()


# ==========================================
# 5. DELETE PROMPT
# ==========================================

def delete_prompt(prompt_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM prompt_versions
            WHERE prompt_id = ?
        """, (prompt_id,))

        cursor.execute("""
            DELETE FROM prompts
            WHERE id = ?
        """, (prompt_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ==========================================
# 6. UPDATE PROMPT + SAVE OLD VERSION
# ==========================================

def update_prompt(prompt_id, title, prompt_text, category):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Get existing prompt
        cursor.execute("""
            SELECT title, prompt_text, category
            FROM prompts
            WHERE id = ?
        """, (prompt_id,))

        old_prompt = cursor.fetchone()

        if old_prompt is None:
            print("UPDATE FAILED: Prompt ID not found:", prompt_id)
            return False

        # Normalize values before comparison
        old_prompt = (
            old_prompt[0] or "",
            old_prompt[1] or "",
            old_prompt[2] or ""
        )

        new_prompt = (
            title or "",
            prompt_text or "",
            category or ""
        )

        # Check whether content changed
        if old_prompt == new_prompt:
            print("NO CHANGES DETECTED:", prompt_id)
            return False

        # Find next version number
        cursor.execute("""
            SELECT COALESCE(MAX(version_number), 0)
            FROM prompt_versions
            WHERE prompt_id = ?
        """, (prompt_id,))

        last_version = cursor.fetchone()[0]
        next_version = last_version + 1

        # Save previous content as a version
        cursor.execute("""
            INSERT INTO prompt_versions (
                prompt_id,
                version_number,
                title,
                prompt_text,
                category
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            prompt_id,
            next_version,
            old_prompt[0],
            old_prompt[1],
            old_prompt[2]
        ))

        # Update current prompt
        cursor.execute("""
            UPDATE prompts
            SET title = ?,
                prompt_text = ?,
                category = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            title,
            prompt_text,
            category,
            prompt_id
        ))

        connection.commit()

        print(
            "PROMPT UPDATED:",
            prompt_id,
            "| VERSION CREATED:",
            next_version
        )

        return True

    except Exception as error:
        connection.rollback()
        print("UPDATE ERROR:", error)
        raise

    finally:
        connection.close()


# ==========================================
# 7. GET PROMPT VERSION HISTORY
# ==========================================

def get_prompt_versions(prompt_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                prompt_id,
                version_number,
                title,
                prompt_text,
                category,
                saved_at
            FROM prompt_versions
            WHERE prompt_id = ?
            ORDER BY version_number DESC
        """, (prompt_id,))

        return cursor.fetchall()

    finally:
        connection.close()


# ==========================================
# 8. RESTORE PREVIOUS VERSION
# ==========================================

def restore_prompt_version(prompt_id, version_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Get selected previous version
        cursor.execute("""
            SELECT title, prompt_text, category
            FROM prompt_versions
            WHERE id = ? AND prompt_id = ?
        """, (version_id, prompt_id))

        selected_version = cursor.fetchone()

        if selected_version is None:
            return False

        # Restore using normal update function logic
        cursor.execute("""
            SELECT title, prompt_text, category
            FROM prompts
            WHERE id = ?
        """, (prompt_id,))

        current_prompt = cursor.fetchone()

        if current_prompt is None:
            return False

        current_prompt = (
            current_prompt[0] or "",
            current_prompt[1] or "",
            current_prompt[2] or ""
        )

        selected_version = (
            selected_version[0] or "",
            selected_version[1] or "",
            selected_version[2] or ""
        )

        if current_prompt == selected_version:
            return False

        cursor.execute("""
            SELECT COALESCE(MAX(version_number), 0)
            FROM prompt_versions
            WHERE prompt_id = ?
        """, (prompt_id,))

        next_version = cursor.fetchone()[0] + 1

        # Save current content before restoring
        cursor.execute("""
            INSERT INTO prompt_versions (
                prompt_id,
                version_number,
                title,
                prompt_text,
                category
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            prompt_id,
            next_version,
            current_prompt[0],
            current_prompt[1],
            current_prompt[2]
        ))

        # Restore selected version
        cursor.execute("""
            UPDATE prompts
            SET title = ?,
                prompt_text = ?,
                category = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            selected_version[0],
            selected_version[1],
            selected_version[2],
            prompt_id
        ))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
