import pytest
from sqlalchemy.orm import Session
from src.main.api.db.crud.user_crud import UserCrudDb
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
@pytest.mark.parametrize(
    "create_user_request",
    ["ROLE_USER", "ROLE_CREDIT_SECRET"],
    indirect=True
)
class TestCreatAccount:

    def test_creat_account(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0, "Начальный баланс счёта должен быть равен нулю"
        assert response.number != "", "Номер банковского счёта отсутствует"

        account_from_db = Account.get_account_by_id(db_session, response.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.number == response.number, "Номер счёта в БД не совпадает"
        assert account_from_db.id == response.id, "ID счёта в БД не совпадает"
        assert account_from_db.balance == response.balance, "Баланс счёта в БД не совпадает"

        user_from_db = UserCrudDb.get_user_by_username(
            db_session, create_user_request.username
        )

        assert user_from_db is not None, "Пользователь не найден в БД"
        assert account_from_db.user_id == user_from_db.id, "Счёт принадлежит неверному пользователю"

    def test_create_two_accounts(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account):
        first_account = create_account

        second_account = api_manager.user_steps.create_account(create_user_request)

        assert first_account.id != second_account.id, "ID счетов должны различаться"
        assert first_account.number != second_account.number, "Номера счетов должны различаться"
        assert first_account.balance == 0, "Баланс первого счёта должен быть равен нулю"
        assert second_account.balance == 0, "Баланс второго счёта должен быть равен нулю"

        first_account_from_db = Account.get_account_by_id(db_session, first_account.id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert first_account_from_db is not None, "Первый счёт не найден в БД"
        assert second_account_from_db is not None, "Второй счёт не найден в БД"
        assert first_account.number == first_account_from_db.number, "Номер первого счёта не совпадает с БД"
        assert second_account.number == second_account_from_db.number, "Номер второго счёта не совпадает с БД"
        assert first_account.balance == first_account_from_db.balance, "Баланс первого счёта не совпадает с БД"
        assert second_account.balance == second_account_from_db.balance, "Баланс второго счёта не совпадает с БД"

        user_from_db = UserCrudDb.get_user_by_username(
            db_session, create_user_request.username
        )

        assert user_from_db is not None, "Пользователь не найден в БД"
        assert first_account_from_db.user_id == user_from_db.id, "Первый счёт принадлежит другому пользователю"
        assert second_account_from_db.user_id == user_from_db.id, "Второй счёт принадлежит другому пользователю"

    def test_create_third_account_invalid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account):
        response = api_manager.user_steps.create_account_invalid(
            create_user_request
        )

        response_body = response.json()

        assert response_body[
                   "error"] == "User already has maximum number of accounts(2)", "Некорректное сообщение о превышении лимита счетов"

        user_from_db = UserCrudDb.get_user_by_username(
            db_session, create_user_request.username
        )

        assert user_from_db is not None, "Пользователь не найден в БД"

        accounts_from_db = Account.get_accounts_by_user_id(
            db_session, user_from_db.id
        )

        assert len(accounts_from_db) == 2, "В БД должно быть ровно два банковских счёта"

        expected_ids = {create_account.id, second_account.id}
        actual_ids = {account.id for account in accounts_from_db}

        assert expected_ids == actual_ids, "ID счетов в БД не совпадают с ожидаемыми"


@pytest.mark.api
class TestCreateAccountAccess:

    def test_create_account_unauthorized(self, api_manager: ApiManager):
        response = api_manager.user_steps.create_account_unauthorized()
        response_body = response.json()

        assert response_body["code"] == 401, "Ожидался код ошибки 401"
        assert response_body["message"] == "JWT Token not found", "Некорректное сообщение об отсутствии токена"

    def test_create_account_forbidden(self, api_manager: ApiManager):
        response = api_manager.admin_steps.create_account_forbidden()
        response_body = response.json()

        assert response_body[
                   "error"] == "Admins cannot create bank accounts", "Некорректное сообщение о запрете создания счёта администратором"
