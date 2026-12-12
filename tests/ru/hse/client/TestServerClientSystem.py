import os
import shutil
import time
from pathlib import Path
from secrets import token_hex, token_urlsafe
from subprocess import PIPE, Popen, TimeoutExpired  # nosec B404

import pytest

from ru.hse.client.Client import Client


def _wait_server(process: Popen, log: Path) -> None:
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline and process.poll() is None:
        if "Server is running on http://localhost:7000" in log.read_text(
            errors="replace"
        ):
            return
        time.sleep(0.1)
    pytest.fail(f"Server did not start.\n{log.read_text(errors='replace')}")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self, tmp_path_factory):
        if os.getenv("SERVER_URL"):
            yield
            return

        java = shutil.which("java")
        if java is None:
            pytest.fail("Java is required for system tests")
        jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
        workdir = tmp_path_factory.mktemp("db")
        log = workdir / "server.log"
        # Только сервер из проекта, без shell и аргументов от пользователя.
        with (
            log.open("w") as output,
            Popen(  # nosec B603
                [java, "-jar", str(jar)],
                cwd=workdir,
                stdout=output,
                stdin=PIPE,
                text=True,
            ) as process,
        ):
            try:
                _wait_server(process, log)
                yield
            finally:
                try:
                    process.communicate("stop\n", timeout=5)
                except TimeoutExpired:
                    process.kill()
                    process.wait()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        login = f"loginRegisterCorrect_{token_hex(8)}"
        account = self.client.register(login, token_urlsafe(16))
        assert account is not None
        assert account.active_session is not None
        assert self.client.logout(account)

    def test_client_login_success(self):
        login = f"loginCorrectForRelogin_{token_hex(8)}"
        password = token_urlsafe(16)
        account = self.client.register(login, password)
        assert self.client.logout(account)
        account = self.client.login(login, password)
        assert account is not None
        assert account.active_session is not None
        assert self.client.logout(account)
