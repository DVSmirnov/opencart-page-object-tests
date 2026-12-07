import pytest

from page_object.register_page import RegisterPage
from test_data.generators import new_customer


@pytest.fixture
def customer():
    return new_customer()


@pytest.fixture
def registered_customer(browser, customer):
    """Покупатель, зарегистрированный через интерфейс (после регистрации магазин сразу его логинит)."""
    RegisterPage(browser).register_new_account(**customer)
    return customer


def test_register_new_customer(browser, customer):
    register_page = RegisterPage(browser)

    register_page.register_new_account(**customer)

    assert "Your Account Has Been Created!" in register_page.heading_text(
        "Your Account Has Been Created!"
    )


def test_login_customer(browser, registered_customer):
    register_page = RegisterPage(browser)
    register_page.logout()
    assert "Account Logout" in register_page.heading_text("Account Logout")

    register_page.login(registered_customer["email"], registered_customer["password"])

    assert "My Account" in register_page.account_heading_text("My Account")


def test_logout_customer(browser, registered_customer):
    register_page = RegisterPage(browser)

    register_page.logout()

    assert "Account Logout" in register_page.heading_text("Account Logout")
