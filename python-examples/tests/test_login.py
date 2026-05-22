import logging
import os
import sys
import configparser
from pathlib import Path
import pytest


def find_scripts_dir():
    """Find the shared maintenance scripts from normal or sandboxed pytest paths."""
    test_path = Path(__file__).resolve()
    candidates = [
        test_path.parents[2] / "scripts",
        Path.cwd().resolve().parent / "scripts",
    ]
    return next((path for path in candidates if (path / "termhub_auth.py").exists()), candidates[0])


SCRIPTS_DIR = str(find_scripts_dir())
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from termhub_auth import first_present, request_access_token
from .auth_token import TOKEN_PATH
from .sample_output import log_sample


@pytest.fixture(scope="module")
def load_config():
    """
    Load configuration settings
    """
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.ini')
    # Create a ConfigParser object & read the file
    config = configparser.ConfigParser()
    config.read(config_path)
    return config


class TestLogin:
    """
    Test case to get the authorization token from a valid account. You will need to run this class first to get your
    Authorization token, which is saved locally for the other tests to pass as a bearer token.
    """
    
    # Create logger from pytest.ini settings
    logger = logging.getLogger(__name__)
    
    # This tests your login credentials and saves an access token for later tests.
    def test_login(self, load_config):
        """
        Test the login endpoint and save the authentication token outside test output.
        """
        url: str = load_config.get("default", "url")
        username = first_present(
            os.getenv("TERMHUB_USER"),
            os.getenv("TERMHUB_USERNAME"),
            os.getenv("USER_NAME"),
            os.getenv("USERNAME"),
            load_config.get("default", "username"),
        )
        password = first_present(
            os.getenv("TERMHUB_PASSWORD"),
            os.getenv("PASSWORD"),
            load_config.get("default", "password"),
        )
        
        self.logger.info("username = <configured>")
        
        try:
            access_token = request_access_token(url, username, password)
        except RuntimeError as error:
            pytest.fail(str(error))
        
        self.logger.info("Authorization token acquired.")

        with open(TOKEN_PATH, "w", encoding="utf-8") as token_file:
            token_file.write(access_token)
        try:
            os.chmod(TOKEN_PATH, 0o600)
        except OSError:
            pass
        log_sample(self.logger, "Login", f"token saved to {TOKEN_PATH.name}")
