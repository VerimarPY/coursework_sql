"""
EnglishCard - Приложение для изучения английского языка
Базовый файл-заготовка для курсовой работы
Студенту необходимо доработать этот файл в соответствии с заданием
"""

import streamlit as st
import psycopg2
import pandas as pd
import random
import os
import json


from dotenv import load_dotenv
from psycopg2 import sql


load_dotenv()

# ============================================================
# НАСТРОЙКА СТРАНИЦЫ
# ============================================================
st.set_page_config(
    page_title="EnglishCard - Изучение английского",
    page_icon="📚",
    layout="wide"
)


# ============================================================
# РАБОТА С БАЗОЙ ДАННЫХ (НЕОБХОДИМО РЕАЛИЗОВАТЬ)
# ============================================================
class DataBase:
    def __init__(self, name_db, user, password):
        self.conn = psycopg2.connect(database=name_db, user=user, password=password)

    def close(self):
        self.conn.close()

    def create_table(self, name_table: str, column : list):        
        ''' 
        Метод создания таблицы, принимает название таблицы и список строк в качестве колонок 
        пример:  ['id SERIAL PRIMARY KEY', 'username VARCHAR(255) NOT NULL']
        '''
        try: 
            with self.conn.cursor() as cur:  
                cur.execute(f'CREATE TABLE IF NOT EXISTS {name_table}({', '.join(column)});')    
                self.conn.commit() 
                print(f'Таблица {name_table} успешно создана!')
        except psycopg2.Error as e:
            self.conn.rollback()
            raise ValueError (f'Ошибка создания таблицы {e}')

    def add_table(self, name_table: str, data: dict, returning=None):
        '''
        Метод заполнения данными таблицу, ожидает словарь, в котором название ключа равно названию колонки
        Также принимает необязательный параметр returning, колонка, которая будет возвращена при успешном добавлении данных
        '''
        try:    
            with self.conn.cursor() as cur: 
                str_column = ', '.join(list(data.keys()))  
                if returning is not None:
                    cur.execute(f''' 
                        INSERT INTO {name_table}({str_column})
                        VALUES ({'%s, ' * (len(data) - 1)} %s) 
                        ON CONFLICT DO NOTHING
                        RETURNING {returning}
                    ''', tuple(data.values())
                    )
                    returning_value = cur.fetchone()
                    self.conn.commit() 
                    return returning_value
                else:
                    cur.execute(f''' 
                        INSERT INTO {name_table}({str_column})
                        VALUES ({'%s, ' * (len(data) - 1)} %s)
                    ''', tuple(data.values())
                    )
                    self.conn.commit() 
                    print(f'Значение успешно добавлено.')
        except psycopg2.Error as e:
            self.conn.rollback()
            raise ValueError (f'Ошибка добавления данных {e}')

    def get_id_table(self, name_table: str, column: str, value: str, column_id: str):
        ''' 
        Метод для получения id значения из таблицы по переданному аргументу.
        Если переданного значения в таблице нет, метод создаст его и вернет id
        '''
        new_value = value.lower().strip()
        with self.conn.cursor() as cur:
            cur.execute(f''' 
            SELECT {column_id}
            FROM {name_table}
            WHERE {column} = %s
            ''', (new_value,)
            )
            id = cur.fetchone()
            if id is None:
                cur.execute(f'''
                    INSERT INTO {name_table} ({column})
                    VALUES (%s)
                    RETURNING {column_id}
                ''', (new_value,))
                new_id = cur.fetchone()
                self.conn.commit()
                return new_id[0]
            else:
                return id[0]

    def select_table(self, name_table:str, column:list, where:list=None) -> list:
        '''
        Метод получения строк по заданным колонкам, возвращает список словарей, в качестве ключей словаря выступают переданные колонки
        Ожидает необязательный параметр where в виде списка, где 1 элемент - колонка по которой проводить выборку, 2 элемент - значение.
        '''
        all_word = []
        with self.conn.cursor() as cur:
            if where is not None:
                cur.execute(f'''
                SELECT {', '.join(column)}
                FROM {name_table}
                WHERE {where[0]} = %s''', (where[1],)
                )
            else:
                cur.execute(f'''
                    SELECT {', '.join(column)}
                    FROM {name_table}
                    '''
                )
            tuple_word = cur.fetchall()
            for word in tuple_word:
                dict_word = dict(zip(column, word))
                all_word.append(dict_word)
        return all_word

    def get_user_words(self, table_1: str, table_2: str, column: list, where: list):
        ''' 
        Метод объединяет общие и персоналные слова и возвращает список словарей, 
        в словари добавлен ключ 'word_type'(common/personal) где common - значения из первой таблицы, 
        personal - значения из второй таблицы
        '''
        list_1 = self.select_table(table_1, column)
        for dict_word in list_1:
            dict_word['word_type'] = 'common'
        list_2 = self.select_table(table_2, column, where)
        for dict_word in list_2:
            dict_word['word_type'] = 'personal'
        return list_1 + list_2    
    
    def add_personal_word(self, name_table, user_id, russian_word, english_word):
        with self.conn.cursor() as cur:
            cur.execute(f''' 
                SELECT 
                    russian_word,
                    english_word
                FROM user_words
                WHERE 
                    user_id = %s AND russian_word = %s AND english_word = %s
            ''', (user_id, russian_word, english_word)
            )
            word = cur.fetchone()
            if word is None:
                word_user = {'user_id': user_id, 'russian_word': russian_word, 'english_word': english_word}
                self.add_table(name_table, word_user)
                return True
            else:
                return False

    def delete_personal_word(self, user_id, word_id):
        with self.conn.cursor() as cur:
            cur.rowcount
            cur.execute(f''' 
                SELECT id
                FROM user_words
                WHERE user_id = %s AND id = %s
            ''', (user_id, word_id)
            )
            word = cur.fetchone()
            if word is not None:
                cur.execute(f''' 
                    DELETE FROM user_words
                    WHERE user_id = %s AND id = %s
                ''', (user_id, word_id)
                )
                self.conn.commit()
                return True
            else:
                return False

    def update_stats(self, user_id, word_id, word_type, is_correct: bool):
        with self.conn.cursor() as cur:
            add_correct = 1 if is_correct else 0
            column_value = (user_id, word_id, word_type)
            cur.execute(
                f"""
                SELECT
                    user_id,
                    word_id,
                    word_type
                FROM learning_stats
                WHERE user_id = %s AND word_id = %s AND word_type = %s
                """, column_value
            )
            word = cur.fetchall()
            if len(word) == 0:
                cur.execute(f"""
                    INSERT INTO learning_stats(user_id, word_id, word_type, correct_answers, total_attempts, last_reviewed)
                    VALUES (%s, %s, %s, %s, 1, CURRENT_TIMESTAMP)
                    """, (*column_value, add_correct)
            )
            else:
                cur.execute(
                f"""
                UPDATE learning_stats
                SET
                correct_answers = correct_answers + {add_correct},
                total_attempts = total_attempts + 1,
                last_reviewed = CURRENT_TIMESTAMP
                WHERE user_id = %s AND word_id = %s AND word_type = %s
                """, column_value
            )
            self.conn.commit()

    def get_statistics(self, user_id):
        """ метод возвращает общую статистику пользователя """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(*) AS studied_words,
                    COALESCE(SUM(total_attempts), 0) AS total_attempts,
                    COALESCE(SUM(correct_answers), 0) AS correct_answers
                FROM learning_stats
                WHERE user_id = %s
            """, (user_id,))
            summ = cur.fetchone()

            cur.execute("""
                SELECT word_id, word_type, correct_answers, total_attempts, last_reviewed
                FROM learning_stats
                WHERE user_id = %s
                ORDER BY last_reviewed DESC
                LIMIT 10
            """, (user_id,))
            history = cur.fetchall()
            
        return summ, history

# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def create_random_words(correct_word, all_words):
    """ функция создания 4 вариантов слов, 1 правильный и 3 случайные"""
    words = [w['english_word'] for w in all_words if w['english_word'] != correct_word]
    random_words = random.sample(words, 3)
    random_words.append(correct_word)
    random.shuffle(random_words)
    return random_words

# ============================================================
# ИНТЕРФЕЙС ПРИЛОЖЕНИЯ (НЕОБХОДИМО ДОРАБОТАТЬ)
# ============================================================

def render_sidebar(db):
    """ Боковая панель с авторизацией"""
    with st.sidebar:
        if st.session_state.user_id is not None:
            st.write(f'Привет, {st.session_state.username}!')
            if st.button('Выйти'):
                st.session_state.user_id = None
                st.rerun()
        else:        
            name = st.text_input('Имя', placeholder='Ваше имя')
            if st.button('Войти'):
                user_id = db.get_id_table('users', 'username', name, 'id')
                st.session_state.user_id = user_id
                st.session_state.username = name
                st.rerun()


def render_study_tab(words, db):
    """ Функция подбора слов, выводит 1 слово на русском и 4 случайных варианта на английском, при ответе обновляет session_state"""
    if 'correct' in st.session_state:
        if st.session_state.correct:
            st.success('Правильно, молодец!')
        else:
            st.error('Неверно. Попробуй еще раз!')
        del st.session_state.correct
    if 'current_word' not in st.session_state:
        st.session_state.current_word = random.choice(words)
        st.session_state.options = create_random_words(
            st.session_state.current_word['english_word'], words
        )
    if st.button('Следующее слово'):
        del st.session_state.current_word
        del st.session_state.options
        st.rerun()

    current = st.session_state.current_word
    correct_word = current['english_word']

    st.subheader(f'Выберите правильный перевод слова: {current["russian_word"]}')
    cols = st.columns(4)
    for i, word in enumerate(st.session_state.options):
        with cols[i]:
            if st.button(word, key=f"opt_{i}", use_container_width=True):
                is_right = (word == correct_word)
                st.session_state.correct = is_right
                db.update_stats(
                    st.session_state.user_id,
                    current['id'],
                    current['word_type'],
                    is_right
                )
                if is_right:
                    del st.session_state.current_word
                    del st.session_state.options
                st.rerun()


def render_add_word_tab(db):
    """ функция добвляет персональное слово, если оно в диапазоне от 1 до 50 символов"""
    if 'new_word' in st.session_state:
        if st.session_state.new_word == 'success':
            st.success('Слово успешно добавлено')
            del st.session_state.new_word
        elif st.session_state.new_word == 'exist':
            st.warning('Такое слово уже существует')
            del st.session_state.new_word
        else:    
            st.error('Недопустимая длинна слова. Введите слово от 1 до 50 символов.')
            del st.session_state.new_word

    ru_word = st.text_input('Русское слово', placeholder='Введите слово на русском')
    en_word = st.text_input('Английское слово', placeholder='Введите слово на английском')

    if st.button('Добавить слово'):
        if len(ru_word) < 1 or len(ru_word) > 50 or len(en_word) < 1 or len(en_word) > 50:
            st.session_state.new_word = 'error'
            st.rerun()
            return
        
        result = db.add_personal_word('user_words', st.session_state.user_id, ru_word, en_word)
        if result:
            st.session_state.new_word = 'success'
        else: 
            st.session_state.new_word = 'exist'
        st.rerun()


def render_delete_word_tab(words, db):
    """ функция удаляет персональное слово"""
    personal_words = [w for w in words if w['word_type'] == 'personal']
    
    if not personal_words:
        st.warning("У вас нет слов для удаления")
        return

    dict_words = {f"{w['russian_word']} — {w['english_word']}": w['id'] for w in personal_words}
    selected_label = st.selectbox("Выберите слово для удаления:", list(dict_words.keys()))
    confirmation = st.checkbox("Подтверждаю удаление выбранного слова")
    if st.button("Удалить слово", disabled=not confirmation):
        word_id = dict_words[selected_label]
        if db.delete_personal_word(st.session_state.user_id, word_id):
            st.success(f"Слово «{selected_label}» удалено.")
            st.rerun()
        else:
            st.error("Не удалось удалить слово.")


def render_statistics_tab(user_id, db):
    """ функция для отображения статистики"""
    summ, history = db.get_statistics(user_id)
    studied_words, total_attempts, correct_answers = summ
    accuracy = (correct_answers / total_attempts) * 100 if total_attempts > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Изучено слов", studied_words)
    col2.metric("Всего попыток", total_attempts)
    col3.metric("Точность ответов", f"{accuracy}%")

    st.subheader("Последние попытки")
    if history:
        table_data = []
        for row in history:
            table_data.append({
                "ID слова": row[0],
                "Тип": row[1],
                "Верно": row[2],
                "Попыток": row[3],
            })
        st.table(table_data)
    else:
        st.warning("Статистика пустая. Начните изучать слова!")


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================
@st.cache_resource
def init_database():
    password = os.getenv('PASSWORD_DB', 'postgres')
    db = DataBase('english_card', 'postgres', password)

    list_column_users = [
        'id SERIAL PRIMARY KEY',
        'username VARCHAR(255) NOT NULL',
        'password VARCHAR(255)',
        'created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP'
    ]
    list_column_common_words = [
        'id SERIAL PRIMARY KEY',
        'russian_word VARCHAR(50) NOT NULL',
        'english_word VARCHAR(50) NOT NULL',
        'created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP',
        'UNIQUE(russian_word, english_word)'
    ]
    list_column_user_words = [
        'id SERIAL PRIMARY KEY',
        'user_id INTEGER NOT NULL',
        'russian_word VARCHAR(50) NOT NULL',
        'english_word VARCHAR(50) NOT NULL',
        'created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP',
        'FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE',
        'UNIQUE(user_id, russian_word, english_word)'
    ]
    list_column_learning_stats = [
        'id SERIAL PRIMARY KEY',
        'user_id INTEGER NOT NULL',
        'word_id INTEGER NOT NULL',
        "word_type VARCHAR(15) CHECK (word_type = 'common' OR word_type = 'personal') NOT NULL",
        'correct_answers INTEGER NOT NULL DEFAULT 0',
        'total_attempts INTEGER NOT NULL DEFAULT 0',
        'last_reviewed TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP',
        'FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE',
        'UNIQUE(user_id, word_id, word_type)'
    ]

    db.create_table('users', list_column_users)
    db.create_table('common_words', list_column_common_words)
    db.create_table('user_words', list_column_user_words)
    db.create_table('learning_stats', list_column_learning_stats)

    with open('words.json', encoding='utf-8') as f:
        json_data = json.load(f)
    for data in json_data:
        db.add_table('common_words', data, 'id')

    return db

def main():
    
    st.title("📚 EnglishCard - Изучай английский с удовольствием!")

    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None

    db = init_database()
    
    render_sidebar(db)

    if st.session_state.user_id is not None:
        words = db.get_user_words(
            'common_words',
            'user_words',
            ['id', 'russian_word', 'english_word'],
            ['user_id', st.session_state.user_id]
        )
        # Создание вкладок
        tab1, tab2, tab3, tab4 = st.tabs(["📖 Изучение", "➕ Добавить слово", "🗑️ Удалить слово", "📊 Статистика"])
        with tab1:
            render_study_tab(words, db)
        with tab2:
            render_add_word_tab(db)
        with tab3:
            render_delete_word_tab(words, db)
        with tab4:
            render_statistics_tab(st.session_state.user_id, db)
    else:
        st.write('Добро пожаловать в EnglishCard. Пожалуйста, авторизуйтесь!')

if __name__ == "__main__":
    main()