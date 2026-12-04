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


load_dotenv()

# ============================================================
# НАСТРОЙКА СТРАНИЦЫ
# ============================================================
# st.set_page_config(
#     page_title="EnglishCard - Изучение английского",
#     page_icon="📚",
#     layout="wide"
# )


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
                    ''', tuple(data.values()))
                    returning_value = cur.fetchone()
                    self.conn.commit() 
                    return returning_value
                else:
                    cur.execute(f''' 
                        INSERT INTO {name_table}({str_column})
                        VALUES ({'%s, ' * (len(data) - 1)} %s)
                    ''', tuple(data.values()))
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
            ''', (new_value,))
            id = cur.fetchone()
            if id is None:
                dict_value = {f'{column}': new_value}
                return self.add_table(name_table, dict_value, column_id)
            else: 
                return id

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
                WHERE {where[0]} = %s''', (where[1],))
            else:
                cur.execute(f'''
                    SELECT {', '.join(column)}
                    FROM {name_table}
                    ''')
            tuple_word = cur.fetchall()
            for word in tuple_word:
                dict_word = dict(zip(column, word))
                all_word.append(dict_word)
        return all_word

    def get_user_words(self, table_1: str, table_2: str, column: list, where: list):
        ''' 
        Метод объединяет общие и персоналные слова и возвращает список словарей, в словари добавлен ключ 'word_type'(common/personal)
        '''
        list_1 = self.select_table(table_1, column)
        for dict_word in list_1:
            dict_word['word_type'] = 'common'
        list_2 = self.select_table(table_2, column, where)
        for dict_word in list_2:
            dict_word['word_type'] = 'personal'
        return list_1 + list_2    
    
    def add_personal_word(user_id, russian_word, english_word):
        """
        TODO: Добавить персональное слово для пользователя
        Проверить, нет ли уже такого слова
        Возвращает True/False
        """
        pass

    def delete_personal_word(user_id, word_id):
        """
        TODO: Удалить персональное слово пользователя
        Возвращает True/False
        """
        pass

    def update_stats(user_id, word_id, word_type, is_correct):
        """
        TODO: Обновить статистику изучения слова
        """
        pass

    def get_statistics(user_id):
        """
        TODO: Получить статистику пользователя
        Возвращает словарь со статистикой
        """
        pass


# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

    """
    TODO: Сгенерировать 4 варианта ответа для викторины
    Один вариант - правильный перевод, остальные - случайные слова из словаря
    Если слов не хватает, можно добавить слова-заглушки
    """
    pass


# ============================================================
# ИНТЕРФЕЙС ПРИЛОЖЕНИЯ (НЕОБХОДИМО ДОРАБОТАТЬ)
# ============================================================

def render_sidebar():
    """
    TODO: Реализовать боковую панель с авторизацией
    - Поле для ввода имени
    - Кнопка входа
    - Приветствие после входа
    - Кнопка выхода
    """
    pass


def render_study_tab(words):
    """
    TODO: Реализовать вкладку изучения слов
    - Отображение текущего слова на русском
    - 4 кнопки с вариантами перевода
    - Обработка правильных/неправильных ответов
    - Кнопка следующего слова
    """
    pass


def render_add_word_tab():
    """
    TODO: Реализовать вкладку добавления слова
    - Поле для ввода слова на русском
    - Поле для ввода перевода
    - Кнопка добавления
    - Уведомление об успешном добавлении
    """
    pass


def render_delete_word_tab(words):
    """
    TODO: Реализовать вкладку удаления слова
    - Выпадающий список с персональными словами пользователя
    - Кнопка удаления
    - Подтверждение удаления
    """
    pass


def render_statistics_tab(user_id):
    """
    TODO: Реализовать вкладку статистики (дополнительное требование)
    - Количество изученных слов
    - Количество попыток
    - Процент правильных ответов
    - История последних попыток
    """
    pass


def render_schema():
    """
    TODO: Реализовать отображение схемы базы данных (дополнительное требование)
    """
    pass


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================

def main():
    password = os.getenv('PASSWORD_DB', 'postgres')
    list_column_users = [
        'id SERIAL PRIMARY KEY',
        'username VARCHAR(255) NOT NULL',
        ' created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP'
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
        'FOREIGN KEY (user_id ) REFERENCES users(id) ON DELETE CASCADE',
        'UNIQUE(user_id, russian_word, english_word)'
    ]
    list_column_learning_stats = [
        'id SERIAL PRIMARY KEY',
        'user_id INTEGER NOT NULL',
        'FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE'
    ]
    db = DataBase('english_card', 'postgres', password)
    db.create_table('users', list_column_users)
    db.create_table('common_words', list_column_common_words)
    db.create_table('user_words', list_column_user_words)
    db.create_table('learning_stats', list_column_learning_stats)
    with open('words.json', encoding='utf-8') as f:
        json_data = json.load(f)
    for data in json_data:
        id_word = db.add_table('common_words', data, 'id')
        if id_word is None:
            continue
        print(f'Значение успешно добавлено: {id_word}')
    id_name = db.get_id_table('users', 'username', 'Anton', 'id')
    print(id_name)


    db.close()    
    """
    Главная функция приложения
    TODO: Реализовать основную логику:
    1. Инициализация БД
    2. Авторизация пользователя
    3. Отображение вкладок с функционалом
    4. Приветственное сообщение для неавторизованных пользователей
    """
    
    # st.title("📚 EnglishCard - Изучай английский с удовольствием!")
    
    # TODO: Инициализация состояния сессии
    # st.session_state.user_id
    # st.session_state.username
    
    # TODO: Инициализация БД
    # init_database()
    
    # TODO: Боковая панель с авторизацией
    # render_sidebar()
    
    # TODO: Основной контент в зависимости от авторизации
    # if st.session_state.user_id:
    #     words = get_user_words(st.session_state.user_id)
    #     # Создание вкладок
    #     tab1, tab2, tab3, tab4 = st.tabs(["📖 Изучение", "➕ Добавить слово", "🗑️ Удалить слово", "📊 Статистика"])
    #     with tab1:
    #         render_study_tab(words)
    #     # ... остальные вкладки
    # else:
    #     # Приветственное сообщение
    #     pass


if __name__ == "__main__":
    main()