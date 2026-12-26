# utils/auth.py
import os

from google_colab_local.constants import GOOGLE_DRIVE_TOKEN_ENV_VAR, TOKEN_ENV_VAR


def get_token_from_env(var_name: str = TOKEN_ENV_VAR) -> str:
    token = os.environ.get(var_name)
    if not token:
        raise RuntimeError(f"{var_name} is not set")
    return token


def get_drive_token_from_env() -> str:
    return get_token_from_env(GOOGLE_DRIVE_TOKEN_ENV_VAR)
