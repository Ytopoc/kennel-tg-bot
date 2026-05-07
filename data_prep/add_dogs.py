from urllib.parse import urlparse, urlunparse
from data_prep.pars import parse
from data_prep.pedigree import pedigree_photo
import sqlite3

def clean_link(link):
    parsed = urlparse(link)
    if not parsed.netloc.endswith("rodovody.com"):
        raise ValueError("Посилання не на rodovody.com")
    if not parsed.scheme:
        link = 'https://' + link

    
    cleaned = parsed._replace(query="")
    return urlunparse(cleaned)

def add_dog(name, link=None, path_photo='photo/dogs/', db_path="dogs.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dog_name TEXT UNIQUE NOT NULL,
            full_name TEXT UNIQUE,
            birthday TEXT,
            country_birth TEXT,
            sex TEXT,
            color TEXT,
            championship TEXT,
            test_dnk_pll TEXT,
            photo_dog TEXT,
            photo_pedigree TEXT,
            pedigree_link TEXT UNIQUE,
            other TEXT,
            google_drive_link TEXT
        )
    """)

    # Якщо додаємо собаку без лінка - просто пробуємо додати dog_name
    if not link:
        try:
            cursor.execute("INSERT INTO dogs (dog_name) VALUES (?)", (name,))
            conn.commit()
            return f"Собака '{name}' успішно додана в базу."
        except sqlite3.IntegrityError:
            return f"❌ Собака з dog_name='{name}' вже існує."
        finally:
            conn.close()

    # Якщо є link - нормалізуємо його
    try:
        link = clean_link(link)
    except ValueError as e:
        conn.close()
        return f"❌ Помилка: {e}"

    dog_info = parse(link, name, path_photo)  # Парсинг
    
    # Перевірка на дублікати


    cursor.execute("""
        SELECT dog_name, full_name, pedigree_link FROM dogs
        WHERE dog_name = ? OR full_name = ? OR pedigree_link = ?
    """, (
        dog_info.get('dog_name'),
        dog_info.get('full_name'),
        link
    ))

    duplicate = cursor.fetchone()
    if duplicate:
        existing_fields = []

        if duplicate[0] == dog_info.get('dog_name'):
            existing_fields.append(f"dog_name='{dog_info.get('dog_name')}'")

        if duplicate[1] == dog_info.get('full_name'):
            existing_fields.append(f"full_name='{dog_info.get('full_name')}'")

        if duplicate[2] == link:
            existing_fields.append(f"pedigree_link='{link}'")

        conn.close()
        return "❌ Не додано. Вже існує запис з: " + ", ".join(existing_fields)
    

    photo_pedigree = pedigree_photo(link, name, path_photo) # Фото таблиці

    # Додавання в БД

    try:
        cursor.execute("""
            INSERT INTO dogs (
                dog_name, full_name, birthday, country_birth, sex, color,
                championship, photo_dog, photo_pedigree,
                pedigree_link
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dog_info.get('dog_name'),
            dog_info.get('full_name'),
            dog_info.get('birthday'),
            dog_info.get('country_birth'),
            dog_info.get('sex'),
            dog_info.get('color'),
            dog_info.get('championship'),
            dog_info.get('photo_dog'),
            photo_pedigree,
            link
        ))

        conn.commit()
        return f"✅ Собака '{dog_info.get('dog_name')}' успішно додана в базу."

    except sqlite3.IntegrityError as e:
        return f"❌ Виникла якась халепа(: {e}"

    finally:
        conn.close()


if __name__ == '__main__':
    print(add_dog('Микита','https://rodovody.com/td/4c774df6d44cb2545645a1a914896d11/'))