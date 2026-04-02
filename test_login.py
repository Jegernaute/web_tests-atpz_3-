import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# автоматично відкриває браузер перед тестом і закриває після
@pytest.fixture()
def driver():
    # налаштування для GITHUB ACTIONS (Headless режим)
    options = Options()
    options.add_argument('--headless') # Запуск без графічного інтерфейсу
    options.add_argument('--no-sandbox') # Обов'язково для серверів Linux
    options.add_argument('--disable-dev-shm-usage') # Вирішує проблеми з пам'яттю
    options.add_argument('--window-size=1920,1080') # Віртуальний розмір екрану
    
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()

# 1. Перевірка успішного входу в систему
def test_successful_login(driver):
    driver.get("https://opensource-demo.orangehrmlive.com/")
    wait = WebDriverWait(driver, 10)
    
    # Чекає завантаження полів і вводить стандартні демо-дані
    username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
    password_field = driver.find_element(By.NAME, "password")
    login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    
    username_field.send_keys("Admin")
    password_field.send_keys("admin123")
    login_button.click()
    
    # перевіряє що в URL після кліку з'явилося слово dashboard
    wait.until(EC.url_contains("dashboard"))
    assert "dashboard" in driver.current_url

# 2. Перевірка помилкового входу (неправильний пароль)
def test_failed_login(driver):
    driver.get("https://opensource-demo.orangehrmlive.com/")
    wait = WebDriverWait(driver, 10)
    
    username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
    password_field = driver.find_element(By.NAME, "password")
    login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    
    username_field.send_keys("Admin")
    password_field.send_keys("wrong_password_123") 
    login_button.click()
    
    # перевіряє що на екрані з'явився блок з текстом Invalid credentials
    error_msg = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".oxd-alert-content-text")))
    assert error_msg.text == "Invalid credentials"

# 3. Перевірка переходу на потрібну сторінку після входу
def test_dashboard_header_after_login(driver):
    driver.get("https://opensource-demo.orangehrmlive.com/")
    wait = WebDriverWait(driver, 10)
    
    wait.until(EC.presence_of_element_located((By.NAME, "username"))).send_keys("Admin")
    driver.find_element(By.NAME, "password").send_keys("admin123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # перевіряє що сторінка завантажилась і бачить H6 заголовок Dashboard
    header = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h6")))
    assert header.text == "Dashboard"

# 4. Перевірка валідації порожніх полів (спроба входу без даних)
def test_empty_fields_login(driver):
    driver.get("https://opensource-demo.orangehrmlive.com/")
    wait = WebDriverWait(driver, 10)
    
    # Гарантує що форма повністю завантажилась чекаючи на поле username
    wait.until(EC.presence_of_element_located((By.NAME, "username")))
    
    # клікає кнопку Login
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Шукає повідомлення про помилки за універсальним класом OrangeHRM
    error_messages = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".oxd-input-field-error-message")))
    
    # Перевіряє що з'явилося рівно 2 повідомлення і їхній текст Required
    assert len(error_messages) == 2, f"Очікували 2 помилки, а отримали {len(error_messages)}"
    assert error_messages[0].text == "Required"
    assert error_messages[1].text == "Required"

# 5. Перевірка функції виходу з системи 
def test_logout(driver):
    driver.get("https://opensource-demo.orangehrmlive.com/")
    wait = WebDriverWait(driver, 10)
    
    # успішно логіниться
    wait.until(EC.presence_of_element_located((By.NAME, "username"))).send_keys("Admin")
    driver.find_element(By.NAME, "password").send_keys("admin123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Чекає завантаження Dashboard і клікає на іконку профілю 
    user_dropdown = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-userdropdown-tab")))
    user_dropdown.click()
    
    # Клікає на Logout у випадаючому меню
    logout_link = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Logout")))
    logout_link.click()
    
    # Перевіряє що перекинуло назад на сторінку логіну
    wait.until(EC.presence_of_element_located((By.NAME, "username")))
    assert "login" in driver.current_url