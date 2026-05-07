import sqlite3
import os
import time
from urllib.parse import urlparse, urlunparse

def clean_link(link):
    parsed = urlparse(link)
    if not parsed.netloc.endswith("rodovody.com"):
        raise ValueError("Посилання не на rodovody.com")
    if not parsed.scheme:
        link = 'https://' + link

    cleaned = parsed._replace(query="")
    return urlunparse(cleaned)

def rename_file_with_retry(old_path, new_path, max_attempts=5):
    for attempt in range(max_attempts):
        try:
            if os.path.exists(old_path):
                os.rename(old_path, new_path)
                return True
            else:
                return False  # Файл не існує
        except Exception as e:
            print(f"Спроба {attempt + 1} невдала: {e}")
            time.sleep(1)  # Зачекати перед наступною спробою
    return False

def edit_el(name, el, tex, db_path="dogs.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Пошук собаки за ім'ям
    cursor.execute("SELECT id, photo_dog, photo_pedigree FROM dogs WHERE dog_name = ?", (name,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return f"❌ Собаку з кличкою '{name}' не знайдено."

    dog_id, current_photo_dog, current_photo_pedigree = row

    # Перевірка дублікатів перед оновленням
    if el == "pedigree_link":
        try:
            tex = clean_link(tex)
        except ValueError as e:
            conn.close()
            return f"❌ Помилка: {e}"

    # Перевірка на дублікати
    if el in ("dog_name", "full_name", "pedigree_link"):
        cursor.execute(f"""
            SELECT id FROM dogs 
            WHERE {el} = ? AND id != ?
        """, (tex, dog_id))

        duplicate = cursor.fetchone()

        if duplicate:
            conn.close()
            return f"❌ Неможливо оновити. '{el}' зі значенням '{tex}' вже існує в іншого запису."

    # Нова кличка - нова назва фото
    if el == "dog_name":
        old_dog_name = name
        new_dog_name = tex
        
        # Шляхи до старих фото
        old_photo_path = os.path.join("photo", "dogs", f"{old_dog_name}.png")
        old_pedigree_photo_path = os.path.join("photo", "dogs", f"{old_dog_name}_pedigree.png")
        
        # Шляхи до нових фото
        new_photo_path = os.path.join("photo", "dogs", f"{new_dog_name}.png")
        new_pedigree_photo_path = os.path.join("photo", "dogs", f"{new_dog_name}_pedigree.png")
        
        # Нові шляхи для БД
        new_photo_db_path = f"photo/dogs/{new_dog_name}.png"
        new_pedigree_db_path = f"photo/dogs/{new_dog_name}_pedigree.png"
        
        try:
            cursor.execute("UPDATE dogs SET dog_name = ?, photo_dog = ?, photo_pedigree = ? WHERE id = ?", 
                          (new_dog_name, new_photo_db_path, new_pedigree_db_path, dog_id))
            conn.commit()
        except Exception as e:
            conn.close()
            return f"❌ Помилка редагування: {e}"
        
        time.sleep(2)
        
        if rename_file_with_retry(old_photo_path, new_photo_path):
            print(f"✅ Переіменовано фото: {old_photo_path} -> {new_photo_path}")
        else:
            print(f"❌ Не вдалося переіменувати фото: {old_photo_path}")
            try:
                cursor.execute("UPDATE dogs SET photo_dog = ? WHERE id = ?", 
                              (f"photo/dogs/{old_dog_name}.png", dog_id))
                conn.commit()
            except Exception as db_error:
                print(f"❌ Помилка відновлення шляху до фото в БД: {db_error}")
        
        # Переіменовуємо фото родоводу
        if rename_file_with_retry(old_pedigree_photo_path, new_pedigree_photo_path):
            print(f"✅ Переіменовано фото родоводу: {old_pedigree_photo_path} -> {new_pedigree_photo_path}")
        else:
            print(f"❌ Не вдалося переіменувати фото родоводу: {old_pedigree_photo_path}")

            try:
                cursor.execute("UPDATE dogs SET photo_pedigree = ? WHERE id = ?", 
                              (f"photo/dogs/{old_dog_name}_pedigree.png", dog_id))
                conn.commit()
            except Exception as db_error:
                print(f"❌ Помилка відновлення шляху до фото родоводу в БД: {db_error}")
        
        conn.close()
        return f"✅ Поле '{el}' успішно оновлено для '{name}' на: {tex}"

    else:
        try:
            cursor.execute(f"UPDATE dogs SET {el} = ? WHERE id = ?", (tex, dog_id))
            conn.commit()
            conn.close()
            return f"✅ Поле '{el}' успішно оновлено для '{name}' на: {tex}"

        except Exception as e:
            conn.close()
            return f"❌ Помилка редагування: {e}"