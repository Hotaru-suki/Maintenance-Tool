from pathlib import Path

from maintenancetool.core.snapshot import collect_snapshot_entries
from maintenancetool.models.schemas import DenyRule, DiscoverConfig, FixedTarget


def test_discovery_skips_managed_and_deny_paths_before_candidate_collection(tmp_path: Path) -> None:
    vendor_root = tmp_path / "Vendor"
    known_cache = vendor_root / "KnownCache"
    denied_cache = vendor_root / "DeniedCache"
    unknown_cache = vendor_root / "UnknownCache"
    windows_root = vendor_root / "Windows"
    for directory in (known_cache, denied_cache, unknown_cache, windows_root):
        directory.mkdir(parents=True)
        (directory / "Cache").mkdir()
        (directory / "Cache" / "payload.bin").write_bytes(b"x" * 8)

    fixed_targets = [
        FixedTarget(id="known", path="F:\\Vendor\\KnownCache", scopeHint="windows"),
    ]
    deny_rules = [
        DenyRule(id="denied", path="F:\\Vendor\\DeniedCache", scopeHint="windows", reason="protected"),
    ]

    def local_path_resolver(path: str, *, scope: str) -> Path:
        if scope != "windows":
            return Path(path)
        return Path(str(path).replace("F:\\Vendor", str(vendor_root)).replace("\\", "/"))

    entries, _progress = collect_snapshot_entries(
        fixed_targets=fixed_targets,
        deny_rules=deny_rules,
        discover_config=DiscoverConfig(pathOverrides=[]),
        local_path_resolver=local_path_resolver,
        collected_at="2026-04-27T00:00:00+00:00",
    )

    discovered_paths = {entry.path for entry in entries if entry.sourceRootId == "F:\\Vendor"}
    assert "F:\\Vendor\\UnknownCache\\Cache" in discovered_paths
    assert not any(path.startswith("F:\\Vendor\\KnownCache") for path in discovered_paths)
    assert not any(path.startswith("F:\\Vendor\\DeniedCache") for path in discovered_paths)
