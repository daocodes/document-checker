"""Fixed application policy for the HTTP layer.

These are tutorial rules, not secrets, so they live in code rather than environment
variables. Provider credentials are still loaded by each service's settings class.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AppConfig:
    # The Vite dev server the frontend runs on.
    allowed_origin: str = "http://localhost:5173"
    # Azure Document Intelligence F0 tier limit: 4 MB per document.
    max_upload_bytes: int = 4 * 1024 * 1024
    # Upload content type -> file suffix used for the temporary file.
    allowed_content_types: dict[str, str] = field(
        default_factory=lambda: {
            "application/pdf": ".pdf",
            "image/jpeg": ".jpg",
            "image/png": ".png",
        }
    )


APP_CONFIG = AppConfig()
