from __future__ import annotations

from dataclasses import dataclass

from maintenancetool.core.scope import is_subpath_or_same, normalize_path, resolve_scope
from maintenancetool.core.safety import iter_effective_deny_rules
from maintenancetool.models.schemas import DenyRule, FixedTarget, ScopeName


@dataclass(frozen=True)
class ScanExclusion:
    scope: ScopeName
    path: str
    reason: str


def build_scan_exclusions(
    *,
    managed_targets: list[FixedTarget],
    deny_rules: list[DenyRule],
) -> list[ScanExclusion]:
    exclusions: list[ScanExclusion] = []
    scopes: set[ScopeName] = {"windows", "wsl"}

    for target in managed_targets:
        if not target.enabled or target.retired:
            continue
        scope = resolve_scope(target.path, target.scopeHint)
        exclusions.append(
            ScanExclusion(
                scope=scope,
                path=normalize_path(target.path, scope),
                reason=f"managed target: {target.id or target.path}",
            )
        )
        scopes.add(scope)

    for scope in scopes:
        for rule in iter_effective_deny_rules(deny_rules, scope=scope):
            if not rule.enabled:
                continue
            exclusions.append(
                ScanExclusion(
                    scope=scope,
                    path=normalize_path(rule.path, scope),
                    reason=f"deny rule: {rule.id or rule.path}",
                )
            )
    return exclusions


def scan_exclusion_reason(path: str, *, scope: ScopeName, exclusions: list[ScanExclusion]) -> str | None:
    normalized = normalize_path(path, scope)
    for exclusion in exclusions:
        if exclusion.scope != scope:
            continue
        if is_subpath_or_same(normalized, exclusion.path, scope):
            return exclusion.reason
    return None
