"""GLMProvider — manages GLM (Zhipu AI) access."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from aidev.core.enums import Capability, ProviderStatus, Severity
from aidev.core.interfaces import AIProvider
from aidev.core.objects import CheckResult
from aidev.core.results import Result, UpdateResult, ValidationError
from aidev.providers.glm.constants import GLM_API_BASE
from aidev.utils.network import check_http_endpoint


class GLMProvider(AIProvider):
    name = "glm"
    display_name = "GLM (Zhipu AI)"
    version = "0.0.0"
    homepage = "https://open.bigmodel.cn"
    description = "Zhipu AI GLM coding assistant"
    capabilities = {Capability.CHAT, Capability.CODE_GEN, Capability.CODE_REVIEW}

    @classmethod
    def get_config_schema(cls) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "api_key": {"type": "string", "description": "Zhipu AI API key"},
                "base_url": {"type": "string", "default": GLM_API_BASE, "description": "API base URL"},
            },
            "required": ["api_key"],
        }

    def validate_config(self, config: dict[str, Any]) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if not config.get("api_key"):
            errors.append(ValidationError(field="api_key", message="API key is required", code="missing_required"))
        return errors

    def check_health(self) -> list[CheckResult]:
        results: list[CheckResult] = []

        # --- Config ---
        config_ok = False  # TODO: read from config store in v2
        results.append(
            CheckResult(
                checker_name="glm_config",
                component="glm",
                severity=Severity.WARNING if not config_ok else Severity.OK,
                passed=config_ok,
                message="API key configured" if config_ok else "No API key configured",
                suggestion=None if config_ok else "Run: aidev provider config glm set api_key <key>",
                repairable=True,
            )
        )

        # --- Network ---
        net_ok = check_http_endpoint(GLM_API_BASE)
        results.append(
            CheckResult(
                checker_name="glm_network",
                component="glm",
                severity=Severity.OK if net_ok else Severity.ERROR,
                passed=net_ok,
                message=f"API endpoint reachable ({GLM_API_BASE})" if net_ok else f"Cannot reach {GLM_API_BASE}",
                suggestion=None if net_ok else "Check your network or VPN connection",
                repairable=False,
            )
        )

        return results

    def install(self) -> Result:
        return Result.ok("GLM is API-only; configured via: aidev provider config glm set api_key <key>")

    def uninstall(self) -> Result:
        return Result.ok("GLM provider unregistered.")

    def update(self, version: str | None = None) -> UpdateResult:
        return UpdateResult(success=True, message="GLM provider updated via aidev.", to_version=version or "latest")

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.HEALTHY

    def get_cli_path(self) -> Path | None:
        return None

    def get_version(self) -> str | None:
        return self.version
