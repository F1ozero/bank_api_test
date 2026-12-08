import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from sqlalchemy.orm import Session
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.model_generator import RandomModelGenerator


@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_between_own_accounts(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=first_account.id, amount=5000)
        deposit_response = api_manager.user_steps.deposit(create_user_request, deposit_request)
        transfer_request = TransferRequest(fromAccountId=first_account.id, toAccountId=second_account.id, amount=2000)
        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
        assert transfer_request.fromAccountId == transfer_response.fromAccountId
        assert transfer_request.toAccountId == transfer_response.toAccountId
        expected_sender_balance = deposit_response.balance - transfer_request.amount
        assert expected_sender_balance == transfer_response.fromAccountIdBalance
        expected_receiver_balance = second_account.balance + transfer_request.amount
        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert sender_from_db is not None
        assert  receiver_from_db is not None
        assert sender_from_db.id == first_account.id
        assert receiver_from_db.id == second_account.id
        assert sender_from_db.balance == expected_sender_balance
        assert receiver_from_db.balance == expected_receiver_balance

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_to_another_user(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        receiver_user_request = RandomModelGenerator.generate(CreateUserRequest)
        receiver_user_request.role = "ROLE_USER"
        api_manager.admin_steps.create_user(receiver_user_request)
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(receiver_user_request)
        deposit_request = DepositRequest(accountId=first_account.id, amount=5000)
        deposit_response = api_manager.user_steps.deposit(create_user_request, deposit_request)
        transfer_request = TransferRequest(fromAccountId=first_account.id, toAccountId=second_account.id, amount=2000)
        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
        assert transfer_request.fromAccountId == transfer_response.fromAccountId
        assert transfer_request.toAccountId == transfer_response.toAccountId
        expected_sender_balance = deposit_response.balance - transfer_request.amount
        assert expected_sender_balance == transfer_response.fromAccountIdBalance
        expected_receiver_balance = second_account.balance + transfer_request.amount
        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert sender_from_db is not None
        assert receiver_from_db is not None
        assert sender_from_db.id == first_account.id
        assert receiver_from_db.id == second_account.id
        assert sender_from_db.balance == expected_sender_balance
        assert receiver_from_db.balance == expected_receiver_balance
        assert sender_from_db.user_id != receiver_from_db.user_id

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_insufficient_balance(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=first_account.id, amount=1000)
        deposit_response = api_manager.user_steps.deposit(create_user_request, deposit_request)
        transfer_request = TransferRequest(fromAccountId=first_account.id, toAccountId=second_account.id, amount=2000)
        transfer_response = api_manager.user_steps.transfer_invalid(create_user_request, transfer_request)
        assert transfer_response.json()["error"] == "Insufficient funds. Current balance: 1000.00, required: 2000.00"
        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert sender_from_db is not None
        assert receiver_from_db is not None
        assert sender_from_db.id == first_account.id
        assert receiver_from_db.id == second_account.id
        assert sender_from_db.balance == deposit_response.balance
        assert receiver_from_db.balance == second_account.balance
        assert sender_from_db.user_id == receiver_from_db.user_id


    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    @pytest.mark.parametrize("amount", [500, 501, 5000, 9999, 10000])
    def test_transfer_valid_amount(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest, amount: float):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=first_account.id, amount=6000)
        api_manager.user_steps.deposit(create_user_request, deposit_request)
        deposit_response = api_manager.user_steps.deposit(create_user_request, deposit_request)
        assert deposit_response.balance == 12000
        transfer_request = TransferRequest(fromAccountId=first_account.id, toAccountId=second_account.id, amount=amount)
        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
        assert transfer_request.fromAccountId == transfer_response.fromAccountId
        assert transfer_request.toAccountId == transfer_response.toAccountId
        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert sender_from_db is not None
        assert receiver_from_db is not None
        assert sender_from_db.id == first_account.id
        assert receiver_from_db.id == second_account.id
        expected_sender_balance = deposit_response.balance - amount
        expected_receiver_balance = second_account.balance + amount
        assert expected_sender_balance == transfer_response.fromAccountIdBalance
        assert expected_sender_balance == sender_from_db.balance
        assert expected_receiver_balance == receiver_from_db.balance

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    @pytest.mark.parametrize("amount", [499, 10001])
    def test_transfer_invalid_amount(self, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest, amount: float):
        first_account = api_manager.user_steps.create_account(create_user_request)
        second_account = api_manager.user_steps.create_account(create_user_request)
        deposit_request = DepositRequest(accountId=first_account.id, amount=6000)
        api_manager.user_steps.deposit(create_user_request, deposit_request)
        deposit_response = api_manager.user_steps.deposit(create_user_request, deposit_request)
        assert deposit_response.balance == 12000
        transfer_request = TransferRequest(fromAccountId=first_account.id, toAccountId=second_account.id, amount=amount)
        transfer_response = api_manager.user_steps.transfer_invalid_amount(create_user_request, transfer_request)
        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)
        assert sender_from_db is not None
        assert receiver_from_db is not None
        assert sender_from_db.id == first_account.id
        assert receiver_from_db.id == second_account.id
        assert sender_from_db.balance == deposit_response.balance
        assert receiver_from_db.balance == second_account.balance
        assert transfer_response.json()["error"] == "Amount must be between 500 and 10000"










