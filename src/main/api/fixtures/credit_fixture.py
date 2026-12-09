import random
import pytest

from src.main.api.models.credit_request import CreditRequest


@pytest.fixture
def credit_request(create_account):
    return CreditRequest(
        accountId=create_account.id,
        amount=random.randint(5000, 15000),
        termMonths=12
    )


@pytest.fixture
def first_active_credit(api_manager, create_user_request, credit_request):
    return api_manager.user_steps.request_credit(
        create_user_request, credit_request
    )


@pytest.fixture
def second_credit_request(second_account, first_active_credit, credit_request):
    return CreditRequest(
        accountId=second_account.id,
        amount=credit_request.amount,
        termMonths=credit_request.termMonths
    )


@pytest.fixture
def invalid_credit_request(create_account, amount, credit_request):
    return CreditRequest(
        accountId=create_account.id,
        amount=amount,
        termMonths=credit_request.termMonths
    )


@pytest.fixture
def boundary_credit_request(create_account, amount, credit_request):
    return CreditRequest(
        accountId=create_account.id,
        amount=amount,
        termMonths=credit_request.termMonths
    )
