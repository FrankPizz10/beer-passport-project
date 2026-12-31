"""Read-only evidence for the actual image used by a local API container."""
import json
import os
import re
from pathlib import Path
import subprocess


def _json_command(command, cwd):
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=10, check=False)
        return json.loads(result.stdout) if result.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def inputs(root):
    data = _json_command(["node", "scripts/local-build-provenance.cjs"], root)
    if (not isinstance(data, dict) or not re.fullmatch(r"[0-9a-f]{40}", str(data.get("sha", "")))
        or type(data.get("dirty")) is not bool
        or not re.fullmatch(r"[0-9a-f]{64}", str(data.get("fingerprint", "")))):
        return None
    return data


def build_environment(root):
    if not (Path(root) / "scripts/local-build-provenance.cjs").is_file():
        raise ValueError("Configured server checkout lacks the provenance helper; update it after the server PR merges")
    data = inputs(root)
    if not data:
        raise ValueError("Build inputs could not be fingerprinted; inspect the server checkout")
    return dict(os.environ, VCS_REF=data["sha"], BP_BUILD_DIRTY=str(data["dirty"]).lower(),
                BP_BUILD_FINGERPRINT=data["fingerprint"])


def inspect(root, container_id, expected=None):
    result = {"state": "unexpected", "image_id": None, "created": None}
    # Read only the image ID from the container. Never inspect its environment.
    image = _json_command(["docker", "inspect", "--format", "{{json .Image}}", container_id], root)
    if not isinstance(image, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        return result
    result["image_id"] = image
    template = ('{"id":{{json .Id}},"created":{{json .Created}},'
                '"sha":{{json (index .Config.Labels "org.opencontainers.image.revision")}},'
                '"dirty":{{json (index .Config.Labels "com.beerpassport.build.dirty")}},'
                '"fingerprint":{{json (index .Config.Labels "com.beerpassport.build.fingerprint")}}}')
    meta = _json_command(["docker", "image", "inspect", "--format", template, image], root)
    if not isinstance(meta, dict) or meta.get("id") != image or not meta.get("created"):
        return result
    result["created"] = meta["created"]
    if not all(meta.get(k) for k in ("sha", "dirty", "fingerprint")):
        result["state"] = "untracked"
        return result
    if (not re.fullmatch(r"[0-9a-f]{40}", str(meta["sha"])) or meta["dirty"] not in ("true", "false")
        or not re.fullmatch(r"[0-9a-f]{64}", str(meta["fingerprint"]))):
        return result
    result.update(sha=meta["sha"], dirty=meta["dirty"] == "true", fingerprint=meta["fingerprint"])
    if expected:
        result["state"] = "matching" if all(result[k] == expected[k] for k in
                                           ("sha", "dirty", "fingerprint")) else "different"
    return result
