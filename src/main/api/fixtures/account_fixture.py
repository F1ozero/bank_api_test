
import pytest


@pytest.fixture
def create_account(api_manager, create_user_request):
    return api_manager.user_steps.create_account(create_user_request)


@pytest.fixture
def second_account(api_manager, create_user_request, create_account):
    return api_manager.user_steps.create_account(create_user_request)


@pytest.fixture
def receiver_account(api_manager, receiver_user_request):
    return api_manager.user_steps.create_account(receiver_user_request)

