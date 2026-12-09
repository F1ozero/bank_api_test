import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb as User


@pytest.mark.api
class TestCrateUser:

    @pytest.mark.parametrize(
        "role",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"]
    )
    def test_creat_user_valid(
            self,
            api_manager: ApiManager,
            db_session: Session,
            new_user_request: CreateUserRequest):

        response = api_manager.admin_steps.create_user(new_user_request)

        assert new_user_request.username == response.username, "Имя пользователя не совпадает"
        assert new_user_request.role == response.role, "Роль пользователя не совпадает"

        user_from_db = User.get_user_by_username(
            db_session, new_user_request.username
        )

        assert user_from_db is not None, "Созданный пользователь не найден в БД"
        assert user_from_db.id == response.id, "ID пользователя в БД не совпадает"
        assert user_from_db.role == response.role, "Роль пользователя в БД не совпадает"
        assert user_from_db.username == new_user_request.username, "Имя пользователя в БД не совпадает"



    @pytest.mark.parametrize(
        "username_length",
        [3, 4, 14, 15]
    )
    def test_create_user_valid_username_length(
            self,
            api_manager: ApiManager,
            username_length: int,
            db_session: Session,
            user_request_with_username_length: CreateUserRequest):

        user_request = user_request_with_username_length

        response = api_manager.admin_steps.create_user(user_request)

        assert len(response.username) == username_length, "Длина имени пользователя не соответствует ожидаемой"
        assert response.username == user_request.username, "Имя пользователя не совпадает"

        user_from_db = User.get_user_by_username(
            db_session, user_request.username
        )

        assert user_from_db is not None, "Пользователь не найден в БД"
        assert user_from_db.username == user_request.username, "Имя пользователя в БД не совпадает"



    @pytest.mark.parametrize(
        "username_length",
        [2, 16]
    )
    def test_create_user_invalid_username_length(
            self,
            api_manager: ApiManager,
            db_session: Session,
            user_request_with_username_length: CreateUserRequest):

        user_request = user_request_with_username_length

        api_manager.admin_steps.create_invalid_user(user_request)

        user_from_db = User.get_user_by_username(
            db_session, user_request.username
        )

        assert user_from_db is None, "В БД создан пользователь с недопустимой длиной имени"



    @pytest.mark.parametrize(
        "username, password",
        [
            ("абв", "Pas!sw0rd"),
            ("ab", "Pas!sw0rd"),
            ("abv!", "Pas!sw0rd"),
            ("maxx1", "Pas!sw0rд"),
            ("Maxx2", "Pas!sw0"),
            ("Maxx3", "PAS!SW0RD"),
            ("Maxx4", "pASSW0RD"),
            ("Maxx5", "PAS!SwRD"),
            ("Maxx6", "pas!sw0rq")
        ]
    )
    def test_creat_user_invalid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            invalid_user_request: CreateUserRequest):

        api_manager.admin_steps.create_invalid_user(invalid_user_request)

        user_from_db = User.get_user_by_username(
            db_session, invalid_user_request.username
        )

        assert user_from_db is None, "В БД создан пользователь с невалидными данными"


