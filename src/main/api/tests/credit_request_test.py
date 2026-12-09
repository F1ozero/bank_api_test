import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.create_user_request import CreateUserRequest
from sqlalchemy.orm import Session
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb
from src.main.api.utils.balance_utils import calculate_balance


@pytest.mark.api
class TestCreditRequest:

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_credit_request_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            credit_request: CreditRequest):
        account = create_account
        expected_balance = calculate_balance(account.balance, credit_request.amount)

        credit_response = api_manager.user_steps.request_credit(create_user_request, credit_request)

        assert credit_request.accountId == credit_response.id, "ID счёта не совпадает"
        assert credit_request.amount == credit_response.amount, "Сумма кредита не совпадает"
        assert credit_request.termMonths == credit_response.termMonths, "Срок кредита не совпадает"
        assert expected_balance == credit_response.balance, "Некорректный баланс после получения кредита"
        assert credit_response.creditId > 0, "Некорректный ID кредита"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.id == account.id, "ID счёта в БД не совпадает"
        assert account_from_db.balance == expected_balance, "Баланс счёта в БД не соответствует ожидаемому"

        credit_from_db = CreditCrudDb.get_credit_by_id(db_session, credit_response.creditId)

        assert credit_from_db is not None, "Кредит не найден в БД"
        assert credit_from_db.id == credit_response.creditId, "ID кредита в БД не совпадает"
        assert credit_from_db.account_id == account.id, "Кредит привязан к неверному счёту"
        assert credit_from_db.amount == credit_request.amount, "Сумма кредита в БД не совпадает"
        assert credit_from_db.term_months == credit_request.termMonths, "Срок кредита в БД не совпадает"


    @pytest.mark.parametrize("amount", [4999, 15001])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_credit_request_invalid_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            invalid_credit_request: CreditRequest):

        account = create_account

        credit_response = api_manager.user_steps.request_credit_invalid(
            create_user_request, invalid_credit_request
        )

        assert credit_response.json()["error"] == "Amount must be between 5000 and 15000", "Некорректное сообщение об ошибке"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.balance == account.balance, "Баланс изменился после отклонения кредита"

        credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, account.id)

        assert len(credits_from_db) == 0, "В БД создан кредит с недопустимой суммой"


    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER"],
        indirect=True
    )
    def test_credit_request_forbidden(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            credit_request: CreditRequest):
        account = create_account

        credit_response = api_manager.user_steps.request_credit_forbidden(create_user_request, credit_request)

        assert credit_response.json()[
                   "detail"] == "Forbidden: ROLE_CREDIT access required", "Пользователь получил некорректное сообщение об отказе"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.balance == account.balance, "Баланс изменился после отказа в кредите"

        credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, account.id)

        assert len(credits_from_db) == 0, "В БД создан кредит для пользователя без права на кредит"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_credit_request_second_credit_forbidden(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account,
            credit_request: CreditRequest,
            first_active_credit,
            second_credit_request: CreditRequest):
        first_account = create_account
        expected_balance = calculate_balance(first_account.balance, credit_request.amount)

        second_credit_response = api_manager.user_steps.request_second_credit_rejected(
            create_user_request, second_credit_request
        )

        assert second_credit_response.json()[
                   "error"] == "Only one active credit allowed per user", "Некорректное сообщение об отказе во втором кредите"

        first_account_from_db = Account.get_account_by_id(db_session, first_account.id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert first_account_from_db is not None, "Первый счёт не найден в БД"
        assert second_account_from_db is not None, "Второй счёт не найден в БД"
        assert first_account_from_db.balance == expected_balance, "Некорректный баланс первого счёта"
        assert second_account_from_db.balance == second_account.balance, "Баланс второго счёта изменился после отказа"

        first_credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, first_account.id)
        second_credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, second_account.id)

        assert len(first_credits_from_db) == 1, "На первом счёте должен быть один кредит"
        assert len(second_credits_from_db) == 0, "На втором счёте не должно быть кредита"
        assert first_credits_from_db[0].id == first_active_credit.creditId, "ID первого кредита не совпадает с БД"


    @pytest.mark.parametrize("amount", [5000, 5001, 14999, 15000])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_credit_request_boundary_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            boundary_credit_request: CreditRequest):

        expected_balance = calculate_balance(
            create_account.balance, boundary_credit_request.amount
        )

        response = api_manager.user_steps.request_credit(
            create_user_request, boundary_credit_request
        )

        assert response.id == create_account.id, "ID банковского счёта не совпадает"
        assert response.amount == boundary_credit_request.amount, "Сумма кредита не совпадает"
        assert response.termMonths == boundary_credit_request.termMonths, "Срок кредита не совпадает"
        assert response.balance == expected_balance, "Некорректный баланс после получения кредита"
        assert response.creditId > 0, "Некорректный ID кредита"

        account_from_db = Account.get_account_by_id(db_session, create_account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.balance == expected_balance, "Некорректный баланс счёта в БД"

        credit_from_db = CreditCrudDb.get_credit_by_id(db_session, response.creditId)

        assert credit_from_db is not None, "Кредит не найден в БД"
        assert credit_from_db.id == response.creditId, "ID кредита не совпадает"
        assert credit_from_db.account_id == create_account.id, "Кредит привязан к неверному счёту"
        assert credit_from_db.amount == boundary_credit_request.amount, "Сумма кредита в БД не совпадает"
        assert credit_from_db.term_months == boundary_credit_request.termMonths, "Срок кредита в БД не совпадает"




