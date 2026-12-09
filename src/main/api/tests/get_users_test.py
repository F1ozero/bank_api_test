import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb
from sqlalchemy.orm import Session


@pytest.mark.api
class TestGetUsers:

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_get_users_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest):

        response = api_manager.admin_steps.get_users()

        found_user = None
        for user in response:
            if user.username == create_user_request.username:
                found_user = user
                break

        assert found_user is not None, "Созданный пользователь отсутствует в списке"
        assert found_user.role == create_user_request.role, "Роль пользователя не совпадает"

        user_from_db = UserCrudDb.get_user_by_username(
            db_session, create_user_request.username
        )

        assert user_from_db is not None, "Пользователь не найден в БД"
        assert found_user.id == user_from_db.id, "ID пользователя не совпадает с БД"
        assert found_user.username == user_from_db.username, "Имя пользователя не совпадает с БД"

    def test_get_users_unauthorized(self, api_manager: ApiManager):
        response = api_manager.admin_steps.get_users_unauthorized()

        assert response.json()["error"] == "Unauthorized", "Некорректное сообщение об отсутствии авторизации"

    @pytest.mark.xfail(
        reason="BUG-001: API returns 401 instead of expected 403",
        strict=True,
        raises=AssertionError
    )
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_get_users_forbidden(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest):

        response = api_manager.admin_steps.get_users_forbidden(
            create_user_request
        )

        assert response.json()[
                   "error"] == "Forbidden: Admin access required", "Некорректное сообщение о запрете доступа"
