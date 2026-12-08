import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.fixture
def create_user_request(api_manager, request):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    if hasattr(request, "param"):
        user_request.role = request.param
    api_manager.admin_steps.create_user(user_request)
    return user_request
