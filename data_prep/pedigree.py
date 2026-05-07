import os
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from PIL import Image
import time

def pedigree_photo(link, name, path_photo='photo/dogs/'):
    driver_path = r"Driver\msedgedriver.exe"  # шлях для дрйверу
    service = Service(driver_path)

    # Створення драйвера
    driver = webdriver.Edge(service=service)
    driver.maximize_window()
    driver.get(link)


    # Пошук таблиці 
    element = driver.find_element(By.ID, "gens-tbl")

    # Отримання розмірів для визначення масштабу сторінки
    table_width = driver.execute_script("return arguments[0].scrollWidth", element)
    table_height = driver.execute_script("return arguments[0].scrollHeight", element)
    window_width = driver.execute_script("return window.innerWidth")
    window_height = driver.execute_script("return window.innerHeight")

    print(f"Размер таблицы: {table_width}x{table_height}")
    print(f"Размер окна: {window_width}x{window_height}")

    # Якщо таблиця більше єкрану - масштабування
    scale = 1.0
    if table_width > window_width or table_height > window_height:
        scale_width = window_width / table_width
        scale_height = window_height / table_height
        scale = min(scale_width, scale_height)
        driver.execute_script(f"document.body.style.transform='scale({scale})'")

    # Скрін
    screenshot_path = f"{path_photo}novalid{name}.png"
    driver.set_page_load_timeout(60)
    driver.implicitly_wait(60)
    driver.execute_script("arguments[0].scrollIntoView(true);", element)
    time.sleep(5)
    element.screenshot(screenshot_path)
    driver.quit()
    valid_path = f"{path_photo + name}_pedigree.png"
    if scale != 1.0:
        im = Image.open(screenshot_path)
        new_width = int(im.width * scale)  
        im_cropped = im.crop((0, 0, new_width, im.height))
        im_cropped.save(valid_path)
        os.remove(screenshot_path)
        print(f"Готово! Скриншот сохранен: {valid_path}")
        
    else:
        print("Обрезки не было")
        os.rename(screenshot_path, valid_path)

    return valid_path

if __name__ == '__main__':
    pedigree_photo('https://rodovody.com/td/008d41ecc5e1da3977c16c082434f852/', 'Kapon')