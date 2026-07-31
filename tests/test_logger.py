"""Unit tests for logger.get_logger()."""

import logging
import shutil
import unittest
from pathlib import Path
from unittest import mock

import logger as logger_module


class GetLoggerTests(unittest.TestCase):
    """Verifies get_logger() creates log output and avoids duplicate handlers."""

    def setUp(self):
        # Redirect log output to a throwaway directory so tests never touch
        # the real logs/ folder or its log file.
        self.temp_log_directory = Path("tests") / "_temp_logs"
        self.directory_patch = mock.patch.object(
            logger_module, "LOG_DIRECTORY", self.temp_log_directory
        )
        self.directory_patch.start()

    def tearDown(self):
        self.directory_patch.stop()
        test_logger = logging.getLogger("test_logger")
        for handler in test_logger.handlers[:]:
            handler.close()
            test_logger.removeHandler(handler)
        shutil.rmtree(self.temp_log_directory, ignore_errors=True)

    def test_get_logger_returns_logger_instance(self):
        result_logger = logger_module.get_logger("test_logger")
        self.assertIsInstance(result_logger, logging.Logger)

    def test_get_logger_creates_log_directory_and_file(self):
        result_logger = logger_module.get_logger("test_logger")
        result_logger.info("sample message")
        expected_log_file = self.temp_log_directory / logger_module.LOG_FILE_NAME
        self.assertTrue(expected_log_file.exists())

    def test_get_logger_does_not_duplicate_handlers(self):
        first_call = logger_module.get_logger("test_logger")
        second_call = logger_module.get_logger("test_logger")
        self.assertEqual(len(first_call.handlers), len(second_call.handlers))
        self.assertIs(first_call, second_call)


if __name__ == "__main__":
    unittest.main()
