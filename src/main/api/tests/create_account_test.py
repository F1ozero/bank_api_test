import pytest
from sqlalchemy.orm import Session
from src.main.api.db.crud.user_crud import UserCrudDb
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.db_fixture import db_session
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
@pytest.mark.parametrize(
    "create_user_request",
    ["ROLE_USER", "ROLE_CREDIT_SECRET"],
    indirect=True
)
class TestCreatAccount:
    def test_creat_account(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0

        account_from_db = Account.get_account_by_id(db_session, response.id)
        assert account_from_db is not None
        assert account_from_db.number == response.number
        assert account_from_db.id == response.id, "Аккаунт не создан, id аккаунта не в БД"
        assert account_from_db.balance == response.balance, "Поле баланса для создоного аккаунта отсутствует в БД"
        assert response.number != ""

        user_from_db = UserCrudDb.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None
        assert account_from_db.user_id == user_from_db.id




    def test_create_two_accounts(self, db_session: Session, api_manager: ApiManager,
                                 create_user_request: CreateUserRequest):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)

        assert first_account.id != second_account.id
        assert first_account.number != second_account.number
        assert first_account.balance == 0
        assert second_account.balance == 0

        first_account_from_db = Account.get_account_by_id(db_session, first_account.id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert first_account_from_db is not None
        assert second_account_from_db is not None
        assert first_account.number == first_account_from_db.number
        assert second_account.number == second_account_from_db.number
        assert first_account.balance == first_account_from_db.balance
        assert second_account.balance == second_account_from_db.balance

        user_from_db = UserCrudDb.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None
        assert first_account_from_db.user_id == user_from_db.id
        assert second_account_from_db.user_id == user_from_db.id


    def test_create_third_account_invalid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        response = api_manager.user_steps.create_account_invalid(create_user_request)
        response_body = response.json()
        assert response_body["error"] == "User already has maximum number of accounts(2)"
        user_from_db = UserCrudDb.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None
        accounts_from_db = Account.get_accounts_by_user_id(db_session, user_from_db.id)
        assert len(accounts_from_db) == 2
        expected_ids = {first_account.id, second_account.id}
        actual_ids = {account.id for account in accounts_from_db}
        assert expected_ids == actual_ids


@pytest.mark.api
class TestCreateAccountAccess:
    def test_create_account_unauthorized(self, api_manager: ApiManager):
        response = api_manager.user_steps.create_account_unauthorized()
        response_body = response.json()
        assert response_body["code"] == 401
        assert response_body["message"] == "JWT Token not found"

    def test_create_account_forbidden(self, api_manager: ApiManager):
        response = api_manager.admin_steps.create_account_forbidden()
        response_body = response.json()
        assert response_body["error"] == "Admins cannot create bank accounts"





