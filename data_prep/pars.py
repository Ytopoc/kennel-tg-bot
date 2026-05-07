import requests
from bs4 import BeautifulSoup
import os

def parse(link, name, path_photo='photo/dogs/'):
    response = requests.get(link)
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "lxml")

    # Пошук потрібної таблиці
    rows = soup.select("tr")
    data = {}

    for row in rows:
        cols = row.find_all("td")
        if len(cols) != 2:
            continue

        key = cols[0].get_text(strip=True)
        value = cols[1].get_text(" ", strip=True)

        data[key] = value

    # Отримання потрібної інфи
    klichka = data.get("Name")
    sex = data.get("Sex")
    date_birth = data.get("Birthday")
    country_birth = data.get("Country birth")
    color = data.get("Color")
    color = color.replace("&", "and") if color else color
    titles = data.get("Championship")
    first_img = soup.find("img", class_="dog-gallery-img")

    save_path = None
    if first_img:
        save_path = f'{path_photo + name}.png'
        img_url = first_img.get("src")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'wb') as f:
            f.write(requests.get(img_url).content)
    else:
        print("Фото не знайдено")

    print("Повне ім'я / Full name:", klichka)
    print("Дата народження / Birthday:", date_birth)
    print(f'Країна народження / Country birth:{country_birth}')
    print(f"Стать / Sex:{sex}")
    print(f"Колір / Color:{color}")
    print("Титули / Championship:", titles)
    
    dog_info = {
    'dog_name': name,
    'full_name': klichka,
    'birthday': date_birth,
    'country_birth': country_birth,
    'sex': sex,
    'color':color,
    'championship': titles,
    'photo_dog': save_path
    }
    return dog_info

if __name__ == '__main__':
    parse('https://rodovody.com/td/f854aa8eaf3685a654ec4ac244176831/', 'Вікторія')

