from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.reqoesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.foundation.reqoesters.crud_requester import CrudRequester
from src.main.api.models.transfer_response import TransferResponse
from src.main.api.models.credit_response import CreditResponse
from requests import Response


class UserSteps(BaseSteps):
    def create_account(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created()
        ).post()
        return response

    def create_account_invalid(self, create_user_request: CreateUserRequest):
        request_spec =  RequestSpecs.auth_headers(
            username=create_user_request.username,
            password=create_user_request.password
        )
        requester = CrudRequester(
            request_spec,
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_conflict()
        )
        response = requester.post(None)
        return response

    def create_account_unauthorized(self):
        request_spec = RequestSpecs.unauth_headers()
        request = CrudRequester(
            request_spec,
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_unauthorized()
        )
        response = request.post(None)
        return  response

    def deposit(self, create_user_request: CreateUserRequest, deposit_request: DepositRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.DEPOSIT,
            ResponseSpecs.request_ok()
        ).post(deposit_request)
        return response

    def deposit_invalid(self, create_user_request: CreateUserRequest, deposit_request: DepositRequest):
        request_spec =  RequestSpecs.auth_headers(
            username=create_user_request.username,
            password=create_user_request.password
        )
        requester = CrudRequester(
            request_spec,
            Endpoint.DEPOSIT,
            ResponseSpecs.request_bad()
        )
        response = requester.post(deposit_request)
        return response

    def transfer(self, create_user_request: CreateUserRequest, transfer_request: TransferRequest) -> TransferResponse:
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.TRANSFER,
            ResponseSpecs.request_ok()
        ).post(transfer_request)
        return response

    def transfer_invalid(self, create_user_request: CreateUserRequest, transfer_request: TransferRequest):
        request_spec =  RequestSpecs.auth_headers(
            username=create_user_request.username,
            password=create_user_request.password
        )
        requester = CrudRequester(
            request_spec,
            Endpoint.TRANSFER,
            ResponseSpecs.request_unprocessable_entity()
        )
        response = requester.post(transfer_request)
        return response

    def transfer_invalid_amount(self, create_user_request: CreateUserRequest, transfer_request: TransferRequest):
        request_spec =  RequestSpecs.auth_headers(
            username=create_user_request.username,
            password=create_user_request.password
        )
        requester = CrudRequester(
            request_spec,
            Endpoint.TRANSFER,
            ResponseSpecs.request_bad()
        )
        response = requester.post(transfer_request)
        return response

    def request_credit(self, create_user_request: CreateUserRequest, credit_request: CreditRequest) -> CreditResponse:
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_created()
        ).post(credit_request)
        return response

    def request_credit_invalid(self, create_user_request: CreateUserRequest, credit_request: CreditRequest) -> Response:
        response = CrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_bad()
        ).post(credit_request)
        return response

    def request_credit_forbidden(self, create_user_request: CreateUserRequest, credit_request: CreditRequest) -> Response:
        response = CrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_forbidden()
        ).post(credit_request)
        return response

    def request_second_credit_rejected(self,create_user_request: CreateUserRequest, credit_request: CreditRequest) -> Response:
        response = CrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_not_found()
        ).post(credit_request)
        return response










