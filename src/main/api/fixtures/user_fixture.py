import pytest
import rstr
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest

@pytest.fixture
def create_user_request(api_manager, request):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    if hasattr(request, "param"):
        user_request.role = request.param
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def receiver_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_USER"
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def new_user_request(role):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = role
    return user_request


@pytest.fixture
def user_request_with_username_length(username_length):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.username = rstr.xeger(
        f"[A-Za-z0-9]{{{username_length}}}"
    )
    return user_request


@pytest.fixture
def invalid_user_request(username, password):
    return CreateUserRequest(
        username=username,
        password=password,
        role="ROLE_USER"
    )


@pytest.fixture
def admin_login_request():
    return LoginUserRequest(
        username="admin",
        password="123456"
    )
