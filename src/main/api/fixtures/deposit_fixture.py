import random
import pytest

from src.main.api.models.deposit_request import DepositRequest


@pytest.fixture
def deposit_request(create_account):
    return DepositRequest(
        accountId=create_account.id,
        amount=random.randint(1000, 9000)
    )


@pytest.fixture
def invalid_deposit_request(create_account, amount):
    return DepositRequest(
        accountId=create_account.id,
        amount=amount
    )


@pytest.fixture
def multiple_deposit_requests(create_account):
    return [
        DepositRequest(
            accountId=create_account.id,
            amount=random.randint(1000, 9000)
        )
        for _ in range(3)
    ]


@pytest.fixture
def funded_account(api_manager, create_user_request, deposit_request):
    return api_manager.user_steps.deposit(
        create_user_request, deposit_request
    )


@pytest.fixture
def low_funded_account(api_manager, create_user_request, create_account):
    deposit_request = DepositRequest(
        accountId=create_account.id,
        amount=random.randint(1000, 4000)
    )

    return api_manager.user_steps.deposit(
        create_user_request, deposit_request
    )


@pytest.fixture
def high_funded_account(api_manager, create_user_request, create_account):
    deposit_request = DepositRequest(
        accountId=create_account.id,
        amount=random.randint(6000, 9000)
    )

    api_manager.user_steps.deposit(
        create_user_request, deposit_request
    )

    return api_manager.user_steps.deposit(
        create_user_request, deposit_request
    )


@pytest.fixture
def boundary_deposit_request(create_account, amount):
    return DepositRequest(
        accountId=create_account.id,
        amount=amount
    )
