from unittest.mock import Mock

from tests.ru.hse.client.TestServerClientSystem import TestServerClientSystem

# pytest запускает фикстуру автоматически, а Mock читает настройки при вызове.
TestServerClientSystem.server_for_tests
Mock.return_value
Mock.side_effect
