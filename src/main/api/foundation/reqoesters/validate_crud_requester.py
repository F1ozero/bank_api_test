import allure

from src.main.api.configs.config import Config
from src.main.api.foundation.reqoesters.crud_requester import CrudRequester
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.models.base_model import BaseModel
from typing import Optional


class ValidateCrudRequester(HttpRequester):
    def __init__(self, request_spec, endpoint, response_spec):
        super().__init__(request_spec, endpoint, response_spec)
        self.crud_requester = CrudRequester(
            request_spec=request_spec,
            endpoint=endpoint,
            response_spec=response_spec
        )

    def post(self, model: Optional[BaseModel] = None) -> Optional[BaseModel]:
        response = self.crud_requester.post(model)
        with allure.step(f"POST {Config.fetch("backendUrl")}{self.endpoint.value.url} and Validated Model"):
            allure.attach(f"Validated Model response: {self.endpoint.value.response_model.__name__}")
            return self.endpoint.value.response_model.model_validate(response.json())

    def delete(self, user_id: int):
        response = self.crud_requester.delete(user_id)
        if self.endpoint.value.response_model is not None:
            with allure.step(
                    f"DELETE {Config.fetch("backendUrl")}{self.endpoint.value.url}/{user_id} and Validated Model"):
                return self.endpoint.value.response_model.model_validate(response.json())
        return None

    def get(self) -> list[BaseModel]:
        response = self.crud_requester.get()
        users = []
        with allure.step(f"GET {Config.fetch("backendUrl")}{self.endpoint.value.url} and Validated Model"):
            for user in response.json():
                validated_user = self.endpoint.value.response_model.model_validate(user)
                users.append(validated_user)
            return users