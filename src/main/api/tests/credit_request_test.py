import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.create_user_request import CreateUserRequest
from sqlalchemy.orm import Session
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb


@pytest.mark.api
class TestCreditRequest:
    @pytest.mark.parametrize("amount", [5000, 5001, 10000, 14999, 15000])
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
            amount: float):
        account = api_manager.user_steps.create_account(create_user_request)
        credit_request = CreditRequest(accountId=account.id, amount=amount, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(create_user_request, credit_request)
        assert credit_request.accountId == credit_response.id
        assert credit_request.amount == credit_response.amount
        assert credit_request.termMonths == credit_response.termMonths
        expected_balance = account.balance + credit_request.amount
        assert expected_balance == credit_response.balance
        assert credit_response.creditId > 0
        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.id == account.id
        assert account_from_db.balance == expected_balance
        credit_from_db = CreditCrudDb.get_credit_by_id(db_session, credit_response.creditId)
        assert credit_from_db is not None
        assert credit_from_db.id == credit_response.creditId
        assert credit_from_db.account_id == account.id
        assert credit_from_db.amount == credit_request.amount
        assert credit_from_db.term_months == credit_request.termMonths

    @pytest.mark.parametrize("amount", [4999, 15001])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect= True
    )
    def test_credit_request_invalid_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            amount: float):
        account = api_manager.user_steps.create_account(create_user_request)
        credit_request = CreditRequest(accountId=account.id, amount=amount, termMonths=12)
        credit_response = api_manager.user_steps.request_credit_invalid(create_user_request, credit_request)
        assert credit_response.json()["error"] == "Amount must be between 5000 and 15000"
        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.balance == account.balance
        credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, account.id)
        assert len(credits_from_db) == 0


    @pytest.mark.parametrize("amount", [10000])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER"],
        indirect= True
    )
    def test_credit_request_forbidden(self, db_session:Session, api_manager: ApiManager,create_user_request: CreateUserRequest, amount: float):
        account = api_manager.user_steps.create_account(create_user_request)
        credit_request = CreditRequest(accountId=account.id, amount=amount, termMonths=12)
        credit_response = api_manager.user_steps.request_credit_forbidden(create_user_request, credit_request)
        assert credit_response.json()["detail"] == "Forbidden: ROLE_CREDIT access required"
        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None
        assert account_from_db.balance == account.balance
        credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, account.id)
        assert len(credits_from_db) == 0

    @pytest.mark.parametrize("amount", [10001])
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_credit_request_second_credit_forbidden(self, db_session:Session, api_manager: ApiManager,create_user_request: CreateUserRequest, amount: float):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        first_credit_request = CreditRequest(accountId=first_account.id, amount=amount, termMonths=12)
        first_credit_response = api_manager.user_steps.request_credit(create_user_request, first_credit_request)
        second_credit_request = CreditRequest(accountId=second_account.id, amount=amount, termMonths=12)
        second_credit_response = api_manager.user_steps.request_second_credit_rejected(create_user_request, second_credit_request)
        assert second_credit_response.json()["error"] == "Only one active credit allowed per user"
        first_account_from_db = Account.get_account_by_id(db_session, first_account.id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert first_account_from_db is not None
        assert second_account_from_db is not None
        assert first_account_from_db.balance == first_account.balance + amount
        assert second_account_from_db.balance == second_account.balance
        first_credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, first_account.id)
        second_credits_from_db = CreditCrudDb.get_credit_by_account_id(db_session, second_account.id)
        assert len(first_credits_from_db) == 1
        assert len(second_credits_from_db) == 0
        assert first_credits_from_db[0].id == first_credit_response.creditId
















