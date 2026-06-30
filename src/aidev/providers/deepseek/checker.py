"""DeepSeek-specific health checkers."""

from aidev.core.enums import Severity
from aidev.core.interfaces import Checker
from aidev.core.objects import CheckResult
from aidev.providers.deepseek.constants import DEEPSEEK_API_BASE
from aidev.utils.network import check_http_endpoint


class DeepSeekAPIChecker(Checker):
    """Check DeepSeek API connectivity and config."""

    name = "deepseek_api"

    def check(self) -> CheckResult:
        net_ok = check_http_endpoint(DEEPSEEK_API_BASE)
        if net_ok:
            return CheckResult(
                checker_name=self.name, component="deepseek",
                severity=Severity.OK, passed=True,
                message=f"API endpoint reachable ({DEEPSEEK_API_BASE})",
            )
        return CheckResult(
            checker_name=self.name, component="deepseek",
            severity=Severity.ERROR, passed=False,
            message=f"Cannot reach {DEEPSEEK_API_BASE}",
            suggestion="Check your network or VPN connection",
        )
