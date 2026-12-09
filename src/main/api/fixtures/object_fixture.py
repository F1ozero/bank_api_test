from typing import List, Any
import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_response import CreateUserResponse
import logging


@pytest.fixture
def created_obj():
    objects: List[Any] = []
    yield objects
    clean_user(objects)


def clean_user(objects: List[Any]):
    api_manager = ApiManager(objects)
    errors = []

    for u in objects:
        if isinstance(u, CreateUserResponse):
            try:
                api_manager.admin_steps.delete_user(u.id)
            except Exception as e:
                logging.error(f"Error deleting user ID: {u.id}, error: {e}")
                errors.append(f"Error deleting user ID: {u.id}, error: {e}")
        else:
            logging.warning(f"Unexpected object type: {type(u).__name__}")

    if errors:
        pytest.fail("\n".join(errors))