import pytest
from selenium import webdriver

from page_object.admin_page import AdminPage
from page_object.auth_page import AuthPage


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        default="chrome",
        choices=["chrome", "firefox", "edge"],
        help="Браузер для тестов",
    )
    parser.addoption(
        "--headless",
        action="store_true",  # флаг: есть в командной строке, значит True
        help="Запуск без окна браузера",
    )
    parser.addoption(
        "--base_url",
        default="http://localhost:8081",
        help="Адрес магазина OpenCart",
    )
    parser.addoption(
        "--admin_user",
        default="admin",
        help="Логин администратора магазина",
    )
    parser.addoption(
        "--admin_password",
        default="admin",
        help="Пароль администратора магазина",
    )


@pytest.fixture
def browser(request):
    browser_name = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    base_url = request.config.getoption("--base_url")

    # Драйверы скачивает сам Selenium (Selenium Manager), вручную ничего ставить не нужно
    if browser_name == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        driver = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
    else:
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        driver = webdriver.Edge(options=options)

    # Одинаковый размер окна, иначе в маленьком окне меню магазина сворачивается
    driver.set_window_size(1920, 1080)
    driver.base_url = base_url

    yield driver

    driver.quit()


@pytest.fixture
def admin_credentials(request):
    return (
        request.config.getoption("--admin_user"),
        request.config.getoption("--admin_password"),
    )


@pytest.fixture
def admin_browser(browser, admin_credentials):
    """Браузер, в котором уже выполнен вход в админку."""
    auth_page = AuthPage(browser)
    admin_page = AdminPage(browser)

    auth_page.open(AuthPage.PATH)
    auth_page.login(*admin_credentials)

    heading = admin_page.heading_text("Dashboard")
    assert "Dashboard" in heading, (
        "Не удалось войти в админку, проверь --admin_user и --admin_password"
    )
    admin_page.close_security_notification()
    return browser
