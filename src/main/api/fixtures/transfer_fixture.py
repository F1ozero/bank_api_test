import random
import pytest

from src.main.api.models.transfer_request import TransferRequest


@pytest.fixture
def transfer_request(create_account, second_account, funded_account):
    return TransferRequest(
        fromAccountId=create_account.id,
        toAccountId=second_account.id,
        amount=random.randint(500, min(10000, int(funded_account.balance)))
    )


@pytest.fixture
def transfer_to_another_user_request(
        create_account, receiver_account, funded_account):
    return TransferRequest(
        fromAccountId=create_account.id,
        toAccountId=receiver_account.id,
        amount=random.randint(500, min(10000, int(funded_account.balance)))
    )


@pytest.fixture
def insufficient_transfer_request(
        create_account, second_account, low_funded_account):
    return TransferRequest(
        fromAccountId=create_account.id,
        toAccountId=second_account.id,
        amount=random.randint(5000, 10000)
    )


@pytest.fixture
def boundary_transfer_request(
        create_account, second_account, high_funded_account, amount):
    return TransferRequest(
        fromAccountId=create_account.id,
        toAccountId=second_account.id,
        amount=amount
    )
