from deep_translator import GoogleTranslator, single_detection
import sqlite3

def translate_to_uk(text):
    if not text:
        return None
    return GoogleTranslator(source='auto', target='uk').translate(text)

def translate_to_en(text):
    try:
        return GoogleTranslator(source='auto', target='en').translate(text)
    except:
        return text

def view_dog(name, db_path="dogs.db"):
    photo_pedigree = None
    photo_dog = None
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT dog_name, full_name, birthday, country_birth, sex, color,
               championship, test_dnk_pll, photo_dog, other,
               photo_pedigree, pedigree_link, google_drive_link
        FROM dogs
        WHERE dog_name = ?
    """, (name,))
    
    row = cursor.fetchone()
    conn.close()

    if not row:
        return f"❌ Собаку з кличкою / Dog name '{name}' не знайдено / not found."

    (
        dog_name, full_name, birthday, country_birth, sex, color,
        championship, test_dnk_pll, photo_dog, other,
        photo_pedigree, pedigree_link, google_drive_link
    ) = row



    # Переклад
    trans_list = [dog_name, country_birth, sex, color]
    uk_list = []
    en_list = []
    for el in trans_list:
        if el:
                uk_list.append(translate_to_uk(el))
                en_list.append(translate_to_en(el))
        else:
            uk_list.append("-")
            en_list.append("-")


    # Обробка None
    full_name = full_name or "-"
    birthday = birthday or "-"
    championship = championship or "-"
    test_dnk_pll = test_dnk_pll or "-"
    other = other or "-"
    pedigree_link = pedigree_link or "-"
    google_drive_link = google_drive_link or "-"

    
    dog_name_uk, country_birth_uk, sex_uk, color_uk = uk_list
    dog_name_en, country_birth_en, sex_en, color_en = en_list

    text = (
        f"🐶 <b>Кличка / Dog name:</b>   {dog_name} / {dog_name_en}\n\n"
        f"📛 <b>Повне ім'я / Full name:</b>   {full_name}\n\n"
        f"🎂 <b>Дата народження / Birthday:</b>   {birthday}\n\n"
        f"🌍 <b>Країна народження / Country of birth:</b>  {country_birth_uk} / {country_birth_en}\n\n"
        f"⚧ <b>Стать / Sex:</b>   {sex_uk} / {sex_en}\n\n"
        f"🎨 <b>Окрас / Color:</b>   {color_uk} / {color_en}\n\n"
        f"🏆 <b>Титули / Titles:</b>   {championship}\n\n"
        f"🧬 <b>Test DNK PLL / Test DNK PLL:</b>   {test_dnk_pll}\n\n"
        f"📦 <b>Додатково / Other:</b>   {other}\n\n"
        f"🔗 <b>Посилання на родовід / Pedigree link:</b>   {pedigree_link}\n\n"
        f"📁 <b>Google Drive / Pedigree, Titles, Photo:</b>   {google_drive_link}"
    )

    return text, photo_dog, photo_pedigree




def get_all_dogs(db_path="dogs.db"):
    """
    Повертає список всіх кличок собак з бази даних.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT dog_name FROM dogs")
        dogs = [row[0] for row in cursor.fetchall()]
        conn.close()
        return dogs
    except Exception as e:
        print(f"❌ Помилка при отриманні списку собак: {e}")
        return []


if __name__ == '__main__':
    print(view_dog('Микита'))