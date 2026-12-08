import pytest
import rstr
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb as User


@pytest.mark.api
class TestCrateUser:
    @pytest.mark.parametrize(
        "role",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
    )
    def test_creat_user_valid(self, api_manager: ApiManager, role: str, db_session: Session):
        create_user_request = RandomModelGenerator.generate(CreateUserRequest)
        create_user_request.role = role
        response = api_manager.admin_steps.create_user(create_user_request)

        assert create_user_request.username == response.username
        assert create_user_request.role == response.role

        user_from_db = User.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None, "Созданного пользователя нет в БД"
        assert  user_from_db.id == response.id
        assert user_from_db.role == response.role
        assert user_from_db.username == create_user_request.username

    @pytest.mark.parametrize(
        "username_length",
        [3, 4, 14, 15]
    )
    def test_create_user_valid_username_length(self,api_manager: ApiManager, username_length: int, db_session: Session):
        create_user_request = RandomModelGenerator.generate(CreateUserRequest)
        create_user_request.username = rstr.xeger(f"[A-Za-z0-9]{{{username_length}}}")
        response = api_manager.admin_steps.create_user(create_user_request)

        assert len(response.username) == username_length
        assert response.username == create_user_request.username
        user_from_db = User.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None
        assert user_from_db.username == create_user_request.username

    @pytest.mark.parametrize(
        "username_length",
        [2, 16]
    )
    def test_create_user_invalid_username_length(self, api_manager: ApiManager, username_length: int, db_session: Session):
        create_user_request = RandomModelGenerator.generate(CreateUserRequest)
        create_user_request.username = rstr.xeger(f"[A-Za-z0-9]{{{username_length}}}")
        api_manager.admin_steps.create_invalid_user(create_user_request)
        user_from_db = User.get_user_by_username(db_session, create_user_request.username)

        assert user_from_db is None, "Пользователь создан, ошибка"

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
    def test_creat_user_invalid(self, db_session: Session, username: str, password: str, api_manager: ApiManager):
        create_user_request = CreateUserRequest(username=username, password=password, role="ROLE_USER")
        api_manager.admin_steps.create_invalid_user(create_user_request)

        user_from_db = User.get_user_by_username(db_session, create_user_request.username)

        assert user_from_db is None, "Пользователь создан, ошибка"

