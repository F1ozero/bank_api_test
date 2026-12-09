import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
class TestUserLogin:

    def test_login_admin(
            self,
            api_manager: ApiManager,
            admin_login_request: LoginUserRequest):
        response = api_manager.admin_steps.login_user(
            admin_login_request
        )

        assert response.token, "Токен авторизации отсутствует или пустой"
        assert admin_login_request.username == response.user.username, "Имя администратора не совпадает"
        assert response.user.role == "ROLE_ADMIN", "Некорректная роль администратора"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_login_user(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest):
        response = api_manager.admin_steps.login_user(
            create_user_request
        )

        assert response.token, "Токен авторизации отсутствует или пустой"
        assert create_user_request.username == response.user.username, "Имя пользователя не совпадает"
        assert response.user.role == create_user_request.role, "Роль пользователя не совпадает"
