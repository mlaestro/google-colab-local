# utils/auth.py
import os

from google_colab_local.constants import TOKEN_ENV_VAR


def get_token_from_env() -> str:
    token = os.environ.get(TOKEN_ENV_VAR)
    if not token:
        raise RuntimeError(f"{TOKEN_ENV_VAR} is not set")
    return token