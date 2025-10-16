from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from webdriver_manager.firefox import GeckoDriverManager
import time
import csv


options = Options()

service = Service(GeckoDriverManager().install())
driver = webdriver.Firefox(service=service, options=options)
import re


address_pattern = r'(\d{5}),?\s?([А-Яа-яёЁ\s\.,-]+),\s?([А-Яа-яёЁ\s\.,0-9]+)'
phone_pattern = r'(\(?\d{1,4}\)?[\s.-]?\d{1,4}[\s.-]?\d{1,4}[\s.-]?\d{1,4})'
email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}'

def extract_data(data):
    addresses = []
    phones = []
    emails = []
    
    for item in data:
        address = re.search(address_pattern, item)
        if address:
            addresses.append(address.group())
        
        phone = re.findall(phone_pattern, item)
        if phone:
            real_phones = []
            for i in phone:
                if len(i) > 9:
                    real_phones.append(i)
            phones.extend(real_phones)
        
        email = re.search(email_pattern, item)
        if email:
            emails.append(email.group())
    
    return addresses, phones, emails


with open("agro.text", mode="w", encoding='utf-8') as file:
    with open("classmates.csv", mode="w", encoding='utf-8') as w_file:
        file_writer = csv.writer(w_file, delimiter = ",", lineterminator="\n")
        file_writer.writerow(["Название", "Адрес", "Телефон", "Email"])
        for i in range(605, 885):
            url = f"https://agrobizneskarta.ru/catalog/?PAGEN_1={i}"
            for _ in range(3): 
                try:
                    driver.get(url)
                    break
                except:
                    pass
            print(i)
            if i == 605:
                time.sleep(15)
            else:
                time.sleep(2)

            buttons = driver.find_elements(By.CLASS_NAME, "c_trigger")
            count = 0
            for btn in buttons:
                try:
                    driver.execute_script("arguments[0].scrollIntoView();", btn)
                    time.sleep(0.5)  # Пауза, чтобы страница успела прокрутиться
                    ActionChains(driver).move_to_element(btn).click(btn).perform()
                    time.sleep(1)  # Ждем пока все откроется
                    try:
                        cur_action = driver.find_elements(By.CLASS_NAME, "contact_info")[count].text.split('\n')
                        addresses, phones, emails = extract_data(cur_action)
                        toWrite = [str(driver.find_elements(By.CLASS_NAME, "catalog_element")[count].text.split('\n')[0]), ';'.join(addresses), ';'.join(phones), ';'.join(emails)]
                        file_writer.writerow(toWrite)
                        file.write(str(driver.find_elements(By.CLASS_NAME, "catalog_element")[count].text.split('\n')[0]) + ' | ' + ' | '.join(cur_action) + '\n')
                    except Exception as e:
                        print(f"Ошибка при чтении: {e}")
                except Exception as e:
                    print(f"Ошибка при нажатии: {e}")
                count += 1

driver.quit()