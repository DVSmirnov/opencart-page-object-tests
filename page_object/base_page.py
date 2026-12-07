from urllib.parse import urljoin

from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

TIMEOUT = 10  # секунд на ожидание элемента


class BasePage:
    def __init__(self, driver):
        self.driver = driver

    def open(self, path=""):
        """Открывает страницу магазина: base_url + путь, без двойных слэшей."""
        base = self.driver.base_url.rstrip("/") + "/"
        self.driver.get(urljoin(base, path.lstrip("/")))

    def click(self, element):
        ActionChains(self.driver).move_to_element(element).pause(0.1).click().perform()

    def _input(self, element, value):
        self.click(element)
        element.clear()
        element.send_keys(value)

    def element(self, locator: tuple):
        """Ждёт, пока элемент станет видимым, и возвращает его."""
        try:
            return WebDriverWait(self.driver, TIMEOUT).until(
                EC.visibility_of_element_located(locator)
            )
        except TimeoutException:
            raise AssertionError(
                f"Элемент {locator} не появился за {TIMEOUT} с "
                f"на странице {self.driver.current_url}"
            ) from None

    def elements(self, locator: tuple):
        """Ждёт, пока элементы станут видимыми, и возвращает их список."""
        try:
            return WebDriverWait(self.driver, TIMEOUT).until(
                EC.visibility_of_all_elements_located(locator)
            )
        except TimeoutException:
            raise AssertionError(
                f"Элементы {locator} не появились за {TIMEOUT} с "
                f"на странице {self.driver.current_url}"
            ) from None

    def wait_text(self, locator: tuple, expected: str):
        """Ждёт, пока в элементе появится ожидаемый текст, и возвращает фактический текст.

        Если текст не появился, ошибки здесь нет: возвращается то, что есть на странице,
        чтобы assert в тесте показал реальное значение.
        """
        try:
            WebDriverWait(self.driver, TIMEOUT).until(
                EC.text_to_be_present_in_element(locator, expected)
            )
        except TimeoutException:
            pass
        return self.element(locator).text

    def accept_alert(self):
        """Ждёт окно подтверждения браузера и нажимает OK."""
        try:
            WebDriverWait(self.driver, TIMEOUT).until(EC.alert_is_present()).accept()
        except TimeoutException:
            raise AssertionError("Окно подтверждения не появилось") from None
