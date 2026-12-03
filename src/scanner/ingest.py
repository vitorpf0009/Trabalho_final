import hashlib
import os
import re
import shutil
import tempfile
import zipfile

from .models import FileEntry, Skill


def _detect_kind(data: bytes) -> str:
    if b"\x00" in data:
        return "binary"
    try:
        data.decode("utf-8")
        return "text"
    except UnicodeDecodeError:
        return "binary"


def _parse_frontmatter(lines):
    fm = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if ":" in line and not line.lstrip().startswith("-"):
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if value:
                fm[key] = value
            else:
                items = []
                j = i + 1
                while j < len(lines) and lines[j].lstrip().startswith("-"):
                    items.append(lines[j].lstrip()[1:].strip().strip("'\""))
                    j += 1
                fm[key] = items if items else ""
                i = j
                continue
        i += 1
    return fm


def _parse_skill_md(texts):
    md = None
    for rel, txt in texts.items():
        if rel.lower().endswith("skill.md"):
            md = txt
            break
    if md is None:
        return "skill", "", []
    lines = md.splitlines()
    name, purpose, tools = "skill", "", []
    if lines and lines[0].strip() == "---":
        end = None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end = i
                break
        fm = _parse_frontmatter(lines[1:end] if end else [])
        lower = {k.lower(): v for k, v in fm.items()}
        name = str(lower.get("name") or "skill")
        purpose = str(lower.get("description") or "")
        raw = lower.get("allowed-tools") or lower.get("allowed_tools") or lower.get("tools") or []
        if isinstance(raw, list):
            tools = [t.strip().strip("'\"") for t in raw if t.strip()]
        else:
            tools = [t.strip().strip("'\"") for t in re.split(r"[,\n]", str(raw)) if t.strip()]
    return name, purpose, tools


def ingest(path: str) -> Skill:
    path = os.path.abspath(path)
    source = path
    temp_root = None

    if zipfile.is_zipfile(path):
        temp_root = tempfile.mkdtemp(prefix="skill_")
        with zipfile.ZipFile(path) as zf:
            zf.extractall(temp_root)
        entries = os.listdir(temp_root)
        root = temp_root
        if len(entries) == 1 and os.path.isdir(os.path.join(temp_root, entries[0])):
            root = os.path.join(temp_root, entries[0])
        skill_id = os.path.splitext(os.path.basename(path))[0]
    elif os.path.isdir(path):
        root = path
        skill_id = os.path.basename(path.rstrip("/"))
    else:
        raise FileNotFoundError(path)

    files, texts = [], {}
    for dirpath, _dirs, filenames in os.walk(root):
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            try:
                data = open(full, "rb").read()
            except OSError:
                continue
            sha = hashlib.sha256(data).hexdigest()
            kind = _detect_kind(data)
            files.append(FileEntry(path=rel, sha256=sha, kind=kind))
            if kind == "text":
                texts[rel] = data.decode("utf-8", errors="replace")

    name, purpose, tools = _parse_skill_md(texts)
    skill = Skill(
        id=skill_id,
        name=name,
        source=source,
        files=files,
        texts=texts,
        declared_purpose=purpose,
        allowed_tools=tools,
    )

    if temp_root:
        shutil.rmtree(temp_root, ignore_errors=True)
    return skill
