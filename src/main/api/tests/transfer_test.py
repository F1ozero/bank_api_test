import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from sqlalchemy.orm import Session
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.utils.balance_utils import calculate_balance
from src.main.api.utils.balance_utils import calculate_sender_balance


@pytest.mark.api
class TestTransfer:

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_between_own_accounts(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account,
            funded_account,
            transfer_request: TransferRequest):
        first_account = create_account

        expected_sender_balance = calculate_sender_balance(funded_account.balance, transfer_request.amount)
        expected_receiver_balance = calculate_balance(second_account.balance, transfer_request.amount)

        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)

        assert transfer_request.fromAccountId == transfer_response.fromAccountId, "ID счёта отправителя не совпадает"
        assert transfer_request.toAccountId == transfer_response.toAccountId, "ID счёта получателя не совпадает"
        assert expected_sender_balance == transfer_response.fromAccountIdBalance, "Некорректный баланс отправителя"

        sender_from_db = Account.get_account_by_id(db_session, first_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert sender_from_db is not None, "Счёт отправителя не найден в БД"
        assert receiver_from_db is not None, "Счёт получателя не найден в БД"
        assert sender_from_db.id == first_account.id, "ID отправителя в БД не совпадает"
        assert receiver_from_db.id == second_account.id, "ID получателя в БД не совпадает"
        assert sender_from_db.balance == expected_sender_balance, "Некорректный баланс отправителя в БД"
        assert receiver_from_db.balance == expected_receiver_balance, "Некорректный баланс получателя в БД"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_to_another_user(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            receiver_account,
            funded_account,
            transfer_to_another_user_request: TransferRequest):
        transfer_request = transfer_to_another_user_request

        expected_sender_balance = calculate_sender_balance(
            funded_account.balance, transfer_request.amount
        )
        expected_receiver_balance = calculate_balance(
            receiver_account.balance, transfer_request.amount
        )

        transfer_response = api_manager.user_steps.transfer(
            create_user_request, transfer_request
        )

        assert transfer_request.fromAccountId == transfer_response.fromAccountId, "ID счёта отправителя не совпадает"
        assert transfer_request.toAccountId == transfer_response.toAccountId, "ID счёта получателя не совпадает"
        assert expected_sender_balance == transfer_response.fromAccountIdBalance, "Некорректный баланс отправителя"

        sender_from_db = Account.get_account_by_id(db_session, create_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, receiver_account.id)

        assert sender_from_db is not None, "Счёт отправителя не найден в БД"
        assert receiver_from_db is not None, "Счёт получателя не найден в БД"
        assert sender_from_db.id == create_account.id, "ID счёта отправителя в БД не совпадает"
        assert receiver_from_db.id == receiver_account.id, "ID счёта получателя в БД не совпадает"
        assert sender_from_db.balance == expected_sender_balance, "Некорректный баланс отправителя в БД"
        assert receiver_from_db.balance == expected_receiver_balance, "Некорректный баланс получателя в БД"
        assert sender_from_db.user_id != receiver_from_db.user_id, "Счета принадлежат одному пользователю"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    def test_transfer_insufficient_balance(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account,
            low_funded_account,
            insufficient_transfer_request: TransferRequest):
        expected_error = (
            f"Insufficient funds. "
            f"Current balance: {low_funded_account.balance:.2f}, "
            f"required: {insufficient_transfer_request.amount:.2f}"
        )

        transfer_response = api_manager.user_steps.transfer_invalid(
            create_user_request, insufficient_transfer_request
        )

        assert transfer_response.json()["error"] == expected_error, "Некорректное сообщение о недостатке средств"

        sender_from_db = Account.get_account_by_id(db_session, create_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert sender_from_db is not None, "Счёт отправителя не найден в БД"
        assert receiver_from_db is not None, "Счёт получателя не найден в БД"
        assert sender_from_db.id == create_account.id, "ID счёта отправителя не совпадает"
        assert receiver_from_db.id == second_account.id, "ID счёта получателя не совпадает"
        assert sender_from_db.balance == low_funded_account.balance, "Баланс отправителя изменился после отказа"
        assert receiver_from_db.balance == second_account.balance, "Баланс получателя изменился после отказа"
        assert sender_from_db.user_id == receiver_from_db.user_id, "Счета принадлежат разным пользователям"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    @pytest.mark.parametrize("amount", [500, 501, 5000, 9999, 10000])
    def test_transfer_valid_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account,
            high_funded_account,
            boundary_transfer_request: TransferRequest):
        transfer_request = boundary_transfer_request

        expected_sender_balance = calculate_sender_balance(
            high_funded_account.balance, transfer_request.amount
        )
        expected_receiver_balance = calculate_balance(
            second_account.balance, transfer_request.amount
        )

        transfer_response = api_manager.user_steps.transfer(
            create_user_request, transfer_request
        )

        assert transfer_request.fromAccountId == transfer_response.fromAccountId, "ID счёта отправителя не совпадает"
        assert transfer_request.toAccountId == transfer_response.toAccountId, "ID счёта получателя не совпадает"
        assert expected_sender_balance == transfer_response.fromAccountIdBalance, "Некорректный баланс отправителя"

        sender_from_db = Account.get_account_by_id(db_session, create_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert sender_from_db is not None, "Счёт отправителя не найден в БД"
        assert receiver_from_db is not None, "Счёт получателя не найден в БД"
        assert sender_from_db.id == create_account.id, "ID счёта отправителя в БД не совпадает"
        assert receiver_from_db.id == second_account.id, "ID счёта получателя в БД не совпадает"
        assert expected_sender_balance == sender_from_db.balance, "Некорректный баланс отправителя в БД"
        assert expected_receiver_balance == receiver_from_db.balance, "Некорректный баланс получателя в БД"

    @pytest.mark.parametrize(
        "create_user_request",
        ["ROLE_USER", "ROLE_CREDIT_SECRET"],
        indirect=True
    )
    @pytest.mark.parametrize("amount", [499, 10001])
    def test_transfer_invalid_amount(
            self,
            db_session: Session,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account,
            second_account,
            high_funded_account,
            boundary_transfer_request: TransferRequest):
        transfer_response = api_manager.user_steps.transfer_invalid_amount(
            create_user_request, boundary_transfer_request
        )

        assert transfer_response.json()[
                   "error"] == "Amount must be between 500 and 10000", "Некорректное сообщение об ошибке"

        sender_from_db = Account.get_account_by_id(db_session, create_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, second_account.id)

        assert sender_from_db is not None, "Счёт отправителя не найден в БД"
        assert receiver_from_db is not None, "Счёт получателя не найден в БД"
        assert sender_from_db.id == create_account.id, "ID счёта отправителя не совпадает"
        assert receiver_from_db.id == second_account.id, "ID счёта получателя не совпадает"
        assert sender_from_db.balance == high_funded_account.balance, "Баланс отправителя изменился после отказа"
        assert receiver_from_db.balance == second_account.balance, "Баланс получателя изменился после отказа"
