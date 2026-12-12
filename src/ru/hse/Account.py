from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse as Response


class Account:
    def __init__(self, login: str):
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data

    @staticmethod
    def _balance_response(
        response: Response, *, withdrawal: bool = False, deposit: bool = False
    ) -> Response:
        if response.code in (Response.CONNECTION_ERROR, Response.NOT_LOGGED):
            return Response(response.code)
        if response.code == Response.INCORRECT_SESSION and not deposit:
            return Response(Response.INCORRECT_SESSION)
        if response.code == Response.UNDEFINED_ERROR:
            return response
        valid = (
            (Response.SUCCEED, Response.NO_MONEY) if withdrawal else (Response.SUCCEED,)
        )
        if response.code in valid and isinstance(response.body, float):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> Response:
        if self.storage is None:
            return Response(Response.CONNECTION_ERROR)
        if self.active_session is None:
            return Response(Response.NOT_LOGGED)
        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._balance_response(response, withdrawal=True)

    def deposit(self, amount: float) -> Response:
        if self.storage is None:
            return Response(Response.CONNECTION_ERROR)
        if self.active_session is None:
            return Response(Response.NOT_LOGGED)
        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._balance_response(response, deposit=True)

    def get_balance(self) -> Response:
        if self.storage is None:
            return Response(Response.CONNECTION_ERROR)
        if self.active_session is None:
            return Response(Response.NOT_LOGGED)
        response = self.storage.get_balance(self.login, self.active_session)
        return self._balance_response(response)
