from __future__ import annotations

import base64
import json

import javaobj


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        data = json.dumps(self.body, allow_nan=False).encode()
        return f"{self.code}|2|{base64.b64encode(data).decode('ascii')}"

    @staticmethod
    def _decode_body(mode: str, body: str) -> object:
        if mode == "1":
            return body
        if mode == "3":
            return OperationResponse.from_string(body)
        if mode != "2":
            raise ValueError("Unknown response mode")
        data = base64.b64decode(body, validate=True)
        if data.startswith(b"\xac\xed\x00\x05"):
            # Сервер передаёт номер сессии и баланс в формате Java.
            try:
                return javaobj.loads(data).value
            except Exception as exc:
                raise ValueError("Invalid Java response") from exc
        return json.loads(data)

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        try:
            parts = string.split("|", 2)
            code = int(parts[0])
            if code < 0:
                return cls(cls.UNDEFINED_ERROR, string)
            if len(parts) == 1:
                return cls(code)
            _, mode, body = parts
            return cls(code, cls._decode_body(mode, body))
        except (ValueError, RecursionError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is None:
            return message
        return f"{message}[{self.body}]"
