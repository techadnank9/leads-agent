from __future__ import annotations

import os


REQUIRED_ENV_VARS = [
    "APIFY_API_TOKEN",
    "EXA_API_KEY",
    "NEVERMINED_API_KEY",
    "PRIVY_APP_ID",
    "PRIVY_APP_SECRET",
]


def validate_required_env() -> None:
    missing = [key for key in REQUIRED_ENV_VARS if not os.getenv(key)]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )
