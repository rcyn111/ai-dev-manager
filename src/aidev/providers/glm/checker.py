"""GLM-specific health checkers."""

from aidev.core.enums import Severity
from aidev.core.interfaces import Checker
from aidev.core.objects import CheckResult
from aidev.providers.glm.constants import GLM_API_BASE
from aidev.utils.network import check_http_endpoint


class GLMAPIChecker(Checker):
    """Check GLM (Zhipu AI) API connectivity and config."""

    name = "glm_api"

    def check(self) -> CheckResult:
        net_ok = check_http_endpoint(GLM_API_BASE)
        if net_ok:
            return CheckResult(
                checker_name=self.name, component="glm",
                severity=Severity.OK, passed=True,
                message=f"API endpoint reachable ({GLM_API_BASE})",
            )
        return CheckResult(
            checker_name=self.name, component="glm",
            severity=Severity.ERROR, passed=False,
            message=f"Cannot reach {GLM_API_BASE}",
            suggestion="Check your network or VPN connection",
        )
