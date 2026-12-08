import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from sqlalchemy.orm import Session



@pytest.mark.api
class TestDeposit:
    @pytest.mark.parametrize("amount", [1000, 1001, 5000, 8999, 9000])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_valid(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest,
                           amount: float):
        account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=account.id, amount=amount)
        response = api_manager.user_steps.deposit(create_user_request, deposit_request)

        assert account.id == response.id
        assert account.balance + deposit_request.amount == response.balance

        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.id == account.id
        assert response.balance == account_from_db.balance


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
            self, db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            amount: float,
            expected_error: str
    ):
        account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=account.id, amount=amount)
        response = api_manager.user_steps.deposit_invalid(create_user_request, deposit_request)
        assert response.json()["error"] == expected_error

        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.id == account.id
        assert account.balance == account_from_db.balance


    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_deposit_multiple_times(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        account = api_manager.user_steps.create_account(create_user_request)
        amounts = [1000, 3000, 5000]
        expected_balance = account.balance
        for amount in amounts:
            deposit_request = DepositRequest(accountId=account.id, amount=amount)
            response = api_manager.user_steps.deposit(create_user_request, deposit_request)
            expected_balance += amount
            assert account.id == response.id
            assert response.balance == expected_balance
        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.id == account.id
        assert expected_balance == account_from_db.balance

