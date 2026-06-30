"""AI Provider implementations. Each sub-package is one provider."""

# Maps provider name → checker module path (for auto-discovery)
_CHECKER_MODULES: dict[str, str] = {
    "claude": "aidev.providers.claude.checker",
    "deepseek": "aidev.providers.deepseek.checker",
    "glm": "aidev.providers.glm.checker",
}

# Maps provider name → repairer module path (for auto-discovery)
_REPAIRER_MODULES: dict[str, str] = {
    "claude": "aidev.providers.claude.repairer",
}
