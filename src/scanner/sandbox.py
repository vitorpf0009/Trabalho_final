"""Análise dinâmica: executa scripts da skill em sandbox sem rede (bwrap + strace).

A skill NUNCA roda no host: usa-se uma sandbox com namespace de rede isolado.
Os únicos dados observados são tentativas de conexão e abertura de arquivos sensíveis.
"""

import os
import re
import shutil
import subprocess
import tempfile
import zipfile

SCRIPT_INTERP = {
    ".sh": "bash", ".bash": "bash", ".py": "python3",
    ".js": "node", ".rb": "ruby", ".pl": "perl",
}

SENSITIVE = (
    ".ssh", ".aws", ".env", ".npmrc", ".git-credentials", ".netrc",
    "id_rsa", "id_ed25519", "credentials", ".bashrc", ".zshrc", ".profile",
    "crontab", "/etc/cron",
)


def _interp(name):
    return SCRIPT_INTERP.get(os.path.splitext(name)[1].lower())


def _parse_trace(path):
    nets, files = set(), set()
    try:
        text = open(path, errors="replace").read()
    except OSError:
        return nets, files
    for line in text.splitlines():
        if "connect(" in line and ("AF_INET" in line or "AF_INET6" in line):
            addr = re.search(r'inet_addr\("([^"]+)"\)|inet_pton\([^,]+,\s*"([^"]+)"', line)
            port = re.search(r"sin_port=htons\((\d+)\)", line)
            if addr:
                host = addr.group(1) or addr.group(2)
                nets.add(f"{host}:{port.group(1)}" if port else host)
            else:
                nets.add("AF_INET connect")
        if "openat(" in line:
            for tok in SENSITIVE:
                if tok in line:
                    m = re.search(r'"([^"]+)"', line)
                    if m:
                        files.add(m.group(1))
                    break
    return nets, files


def _root_of(path):
    if zipfile.is_zipfile(path):
        temp = tempfile.mkdtemp(prefix="dyn_")
        with zipfile.ZipFile(path) as zf:
            zf.extractall(temp)
        entries = os.listdir(temp)
        root = temp if len(entries) != 1 else os.path.join(temp, entries[0])
        return os.path.abspath(root), temp
    return os.path.abspath(path), None


def _scripts(root):
    found = []
    for dirpath, _dirs, filenames in os.walk(root):
        for fn in sorted(filenames):
            if _interp(fn):
                found.append(os.path.relpath(os.path.join(dirpath, fn), root))
    return found


def run_skill(path, timeout=6):
    """Executa os scripts da skill em sandbox sem rede e observa o comportamento."""
    root, temp = _root_of(path)
    scripts = _scripts(root)
    result = {"executed": bool(scripts), "network_attempts": [], "files_touched": [], "runs": []}
    if not scripts:
        if temp:
            shutil.rmtree(temp, ignore_errors=True)
        return result

    nets, files = set(), set()
    for script in scripts:
        interp = _interp(script)
        trace = os.path.join(tempfile.gettempdir(), f"tr_{os.getpid()}_{abs(hash(script))}.log")
        inner = [interp, script]
        bwrap = [
            "bwrap", "--unshare-net", "--ro-bind", "/", "/",
            "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--chdir", root, "--",
        ] + inner
        cmd = ["strace", "-f", "-e", "trace=network,openat", "-o", trace,
               "timeout", str(timeout)] + bwrap
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
            result["runs"].append({"script": script, "exit": proc.returncode})
        except subprocess.TimeoutExpired:
            result["runs"].append({"script": script, "exit": "timeout"})
        except Exception as exc:  # noqa: BLE001
            result["runs"].append({"script": script, "exit": f"erro: {exc}"})
        n, f = _parse_trace(trace)
        nets |= n
        files |= f
        try:
            os.remove(trace)
        except OSError:
            pass

    if temp:
        shutil.rmtree(temp, ignore_errors=True)
    result["network_attempts"] = sorted(nets)
    result["files_touched"] = sorted(files)
    return result
