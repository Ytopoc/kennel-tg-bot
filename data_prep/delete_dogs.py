import sqlite3
import os


def delete_dog(dog_name, db_path="dogs.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Знайти собаку за кличкою
    cursor.execute("""
        SELECT id, dog_name, photo_dog, photo_pedigree 
        FROM dogs 
        WHERE dog_name = ?
    """, (dog_name,))
    
    dog = cursor.fetchone()

    if not dog:
        conn.close()
        return f"❌ Собаку з кличкою '{dog_name}' не знайдено у базі." #Сподіваюсь не потрібно

    dog_id, dog_name_db, photo_dog, photo_pedigree = dog

    deleted_photos = []

    # Видалити фото собаки
    if photo_dog and os.path.exists(photo_dog):
        try:
            os.remove(photo_dog)
            deleted_photos.append(photo_dog)
        except Exception:
            pass

    # Видалити фото родоводу
    if photo_pedigree and os.path.exists(photo_pedigree):
        try:
            os.remove(photo_pedigree)
            deleted_photos.append(photo_pedigree)
        except Exception:
            pass

    # Видалення з БД
    cursor.execute("DELETE FROM dogs WHERE id = ?", (dog_id,))
    conn.commit()
    conn.close()

    msg = f"Собака '{dog_name_db}' успішно видалена."

    if deleted_photos:
        print("\n🖼️ Видалені фото:\n" + "\n".join(f"- {p}" for p in deleted_photos))
    else:
        print("\n⚠️ Фото не знайдено або їх немає.")

    return msg

if __name__ == '__main__':
    print(delete_dog('Микита '))