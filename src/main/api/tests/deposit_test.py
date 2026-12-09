import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from sqlalchemy.orm import Session
from src.main.api.utils.balance_utils import calculate_balance


@pytest.mark.api
class TestDeposit:

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_valid(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            deposit_request: DepositRequest):
        account = create_account
        expected_balance = calculate_balance(account.balance, deposit_request.amount)

        response = api_manager.user_steps.deposit(
            create_user_request, deposit_request
        )

        assert account.id == response.id, "ID банковского счёта не совпадает"
        assert expected_balance == response.balance, "Некорректный баланс после пополнения"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.id == account.id, "ID банковского счёта в БД не совпадает"
        assert response.balance == account_from_db.balance, "Баланс в БД не совпадает с ответом API"

    @pytest.mark.parametrize(
        "amount, expected_error",
        [
            (999, "Amount must be between 1000 and 9000"),
            (-1, "Amount must be greater than 0\nAmount must be between 1000 and 9000"),
            (1, "Amount must be between 1000 and 9000"),
            (-1000, "Amount must be greater than 0\nAmount must be between 1000 and 9000"),
            (9001, "Amount must be between 1000 and 9000"),
            (0, "Amount must be greater than 0\nAmount must be between 1000 and 9000")
        ]
    )
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_invalid_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            invalid_deposit_request: DepositRequest,
            expected_error: str):
        account = create_account

        response = api_manager.user_steps.deposit_invalid(
            create_user_request, invalid_deposit_request
        )

        assert response.json()["error"] == expected_error, "Некорректное сообщение об ошибке"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.id == account.id, "ID банковского счёта в БД не совпадает"
        assert account.balance == account_from_db.balance, "Баланс изменился после отклонения пополнения"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_multiple_times(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            multiple_deposit_requests):
        account = create_account
        expected_balance = account.balance

        for deposit_request in multiple_deposit_requests:
            response = api_manager.user_steps.deposit(
                create_user_request, deposit_request
            )

            expected_balance = calculate_balance(
                expected_balance, deposit_request.amount
            )

            assert account.id == response.id, "ID банковского счёта не совпадает"
            assert response.balance == expected_balance, "Некорректный баланс после пополнения"

        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.id == account.id, "ID банковского счёта в БД не совпадает"
        assert expected_balance == account_from_db.balance, "Итоговый баланс в БД не совпадает с ожидаемым"

    @pytest.mark.parametrize("amount", [1000, 1001, 8999, 9000])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_boundary_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            boundary_deposit_request: DepositRequest):
        expected_balance = calculate_balance(
            create_account.balance,
            boundary_deposit_request.amount
        )

        response = api_manager.user_steps.deposit(
            create_user_request, boundary_deposit_request
        )

        assert response.id == create_account.id, "ID банковского счёта не совпадает"
        assert response.balance == expected_balance, "Некорректный баланс после пополнения"

        account_from_db = Account.get_account_by_id(db_session, create_account.id)

        assert account_from_db is not None, "Банковский счёт не найден в БД"
        assert account_from_db.id == create_account.id, "ID банковского счёта в БД не совпадает"
        assert account_from_db.balance == expected_balance, "Некорректный баланс счёта в БД"

