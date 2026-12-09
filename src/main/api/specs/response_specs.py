from requests import Response
from http import HTTPStatus


class ResponseSpecs:
    @staticmethod
    def request_ok():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.OK, (
                f"Ожидался статус 200, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_created():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.CREATED, (
                f"Ожидался статус 201, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_bad():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.BAD_REQUEST, (
                f"Ожидался статус 400, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_conflict():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.CONFLICT, (
                f"Ожидался статус 409, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_unauthorized():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.UNAUTHORIZED, (
                f"Ожидался статус 401, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_forbidden():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.FORBIDDEN, (
                f"Ожидался статус 403, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_unprocessable_entity():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY, (
                f"Ожидался статус 422, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm

    @staticmethod
    def request_not_found():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.NOT_FOUND, (
                f"Ожидался статус 404, получен {response.status_code}. Ответ: {response.text}"
            )

        return confirm
