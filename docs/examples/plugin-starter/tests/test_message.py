import unittest
from unittest.mock import Mock

from message_source.plugin import open_device


class MessageTests(unittest.TestCase):
    def test_read_formats_and_publishes_the_message(self):
        context = Mock()
        source = open_device("example_message", {
            "message": "Hello from PinPilot",
            "casing": "uppercase",
            "ending": "exclamation",
        }, context)

        result = source.run("read", {})

        self.assertEqual(result, {"message": "HELLO FROM PINPILOT!"})
        context.publish.assert_called_once_with(result)
