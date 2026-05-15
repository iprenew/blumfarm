import cv2
import numpy as np
import pyautogui
import time
import keyboard
import random
import pygetwindow as gw
import glob
import os

from pynput.mouse import Button, Controller

mouse = Controller()
time.sleep(0.5)


def click(x, y):
    mouse.position = (x, y + random.randint(1, 3))
    mouse.press(Button.left)
    mouse.release(Button.left)


def find_and_click_image_in_window(image_path, telegram_window):
    try:
        if telegram_window.title != "TelegramDesktop":  # Проверяем, что заголовок окна соответствует TelegramDesktop
            return False

        if not telegram_window.isActive:  # Проверяем, активно ли окно TelegramDesktop
            telegram_window.activate()  # Активируем окно TelegramDesktop
            time.sleep(0.1)  # Даем немного времени на активацию окна

        # Проверяем, существует ли файл изображения
        if not os.path.exists(image_path):
            return False

        screenshot = pyautogui.screenshot(
            region=(telegram_window.left, telegram_window.top, telegram_window.width, telegram_window.height))
        screenshot_cv2 = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

        template = cv2.imread(image_path, cv2.IMREAD_COLOR)
        template_height, template_width, _ = template.shape

        result = cv2.matchTemplate(screenshot_cv2, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        # Проверяем результат с пороговым значением
        threshold = 0.9  # Уточненное значение порога
        if max_val >= threshold:
            center_x = max_loc[0] + template_width // 2
            center_y = max_loc[1] + template_height // 2

            # Клик с использованием pyautogui
            pyautogui.click(telegram_window.left + center_x, telegram_window.top + center_y)

            return True
        else:
            # Отладочный вывод

            return False

    except Exception as e:
        # В случае ошибки при поиске изображения не выводим сообщение, просто возвращаем False
        return False


def get_telegram_windows(window_name):
    windows = gw.getWindowsWithTitle(window_name)
    telegram_windows = [w for w in windows if 'Telegram' in w.title or 'Телеграм' in w.title]
    return telegram_windows


def find_image_paths(directory, extension='.png'):
    return glob.glob(os.path.join(directory, f'*{extension}'))


# Получение путей к изображениям в текущей директории
current_directory = os.getcwd()
image_paths = find_image_paths(current_directory)

# Оставим только основные изображения для поиска
image_names_to_search = ["start.png", "claim.png", "continue.png", "test.png"]

window_name = "TelegramDesktop"
telegram_windows = get_telegram_windows(window_name)

if not telegram_windows:
    print(f"\nОкна {window_name} не найдены!\nПожалуйста, запустите Telegram, после чего перезапустите бота.")
    exit()

print(f"\nНайдено {len(telegram_windows)} окон {window_name}.")
print(f"Нажмите 's' для старта и 'q' для паузы.")

paused = True
last_check_time = time.time()

while True:
    if keyboard.is_pressed('s'):
        paused = False
        print('Работаю')
        print(f"Для паузы зажмите 'q'")
        time.sleep(0.2)

    if keyboard.is_pressed('q'):
        paused = True
        print('Пауза')
        time.sleep(0.2)

    if paused:
        continue

    for telegram_window in telegram_windows:
        for image_name in image_names_to_search:
            image_path = os.path.join(current_directory, image_name)
            if find_and_click_image_in_window(image_path, telegram_window):
                print(f'В окне {telegram_window.title} найдено и нажато изображение "{image_name}"')

    current_time = time.time()
    if current_time - last_check_time >= 60:
        telegram_windows = get_telegram_windows(window_name)  # Обновляем список окон
        last_check_time = current_time

print('Стоп')
