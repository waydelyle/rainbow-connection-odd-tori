"""Shared integrity, strict I/O, path safety, JSON, PNG, and release checks."""
import sys

sys.dont_write_bytecode = True

import hashlib
import io
import json
import math
import os
import re
import secrets
import stat
import struct
import unicodedata
import zlib

EXPECTED_ORCID = "0009-0002-3379-4540"
EXPECTED_CREATOR_NAME = "Lyle, Wayde"
EXPECTED_ZENODO_VERSION = "v1.0.1"

CANONICAL_PNG_REL = "figures/diagnostic.png"
CANONICAL_PNG_MAX_BYTES = 150 * 1024
CANONICAL_PNG_SIZE = (2400, 1620)
CANONICAL_PNG_COLOR_TYPE = 2
CANONICAL_PNG_BIT_DEPTH = 8

DEFAULT_MAX_FILE_BYTES = 16 * 1024 * 1024

IMMUTABLE_RELEASE_SHA256 = {
    ".gitignore": "126414d3956fa73f95e3bb7c7dc4e28d312ef96eac8b498a6da74d457b1905d7",
    "LICENSE": "87139eeaa93ec7b45b301588027b7eac36bbdf2a43389ce15e93724649624c5b",
    "README.md": "b4bde7b5732168360703cf81aaa6d5fa680920bf0d8e051d50f1d8c46311a018",
    "data/dead_end_ledger.csv": "8c78f6070e0d979e95144cf89b3c38742bf870a2612f7d281621f2c6494b1a34",
    "data/sat_logs/extra.log": "a4e275906ec43e141d727e4ed1b5b1445c0ac571ca878cb122da00d4e62eab8d",
    "data/sat_logs/inversion.log": "947ceb49db3563ac87aab302d5fec209372b91bd14a4cdbfb54bcfe2623abe54",
    "data/sat_logs/mixed.log": "22d0a03f861d3fb89317688cc05bb8c906222b6f9049669676c388a383c5a06e",
    "data/sat_logs/restricted.log": "ec64a1bbf302057cf0ad2747eba8b03056a6a9854247cad635258f846ff7de74",
    "data/sat_logs/run.log": "2dd3b898cb2efab48086bad651356ed038a68b57cd0dabaf599b56f4106c1471",
    "figures/diagnostic.png": "a549843680076338d402161ba92a3c7aaf6172c043718e3a28598bade095716c",
    "paper/PRIOR_ART.md": "f773264271ad4a92a1888c3ba936d7990de1573f1235e9723555f604c30fcba7",
    "paper/PROOF.md": "2395087bdc359db82f95b4623c83e04da36d520620ecb3b499a58cdec5486482",
    "verification/build.sh": "47e982b9e36bb0916b7646d153dd6af4087ddbc495acb00836ff2b54c4795486",
    "verification/search.cpp": "f32ae86fa3ef90fd048a2f2f4366866a94a5cd9232b9319907dcd100dac24b04",
    "witnesses/11x11_10_1_1.edges": "afaf41f4ea541a96e57ee8b82e63f31321fd1254b564595f044849dc80f124ef",
    "witnesses/5x11_7_0_0.edges": "8d6df9275e1097c809f5311650e417d55150567f72edf638a0896a027ff5fbc7",
    "witnesses/5x13_8_0_0.edges": "ec04ba4778d81921207a0d6a9fcbb59924271c61b9abd080e6d61620ba4fc161",
    "witnesses/5x4_4_0_0.edges": "27d1bba1287d7c2d1906cc9d98f5b0caaefb387fcf2dce2594bcac6d8ba91a7f",
    "witnesses/5x5_4_1_1.edges": "c0bd6f03e233baa9c51af9861de8bf85471ad431c0993959bdca3fb08ef45312",
    "witnesses/5x6_5_0_0.edges": "147a6ebad6e713340885e94d940e5d889efe68d0408bbf975b5a407e8c885bdf",
    "witnesses/5x7_5_0_0.edges": "8d434363aff655837efa18699a95c3a0702070894d8196c5c6d4855033db7ad8",
    "witnesses/5x9_6_0_0.edges": "dab346b35c22c89e4a96aa49c36c79b156179ecca050776dd28e5493e9223b4d",
    "witnesses/7x4_5_0_0.edges": "3665531f728ff6855d3e681334ba9e7f59d42b5786b3193e42649d052faa4b44",
    "witnesses/7x6_6_0_0.edges": "9442c836f4de869628239a3551095c1d8ff6980dfe605f49ad62677b03785280",
    "witnesses/7x7_6_1_1.edges": "f067b9ce9ac6d55f03daac3fd06be735edd5f2690f3b5b354d29d93b8f4d1b28",
    "witnesses/7x8_7_0_0.edges": "e30c1fce3bdea23be0d24e55a52dcacf1c724ee2a32e553a68bd7f4ea8212d5d",
    "witnesses/9x4_6_0_0.edges": "8c2659c6a871eeddea248941aec1b326f85df3c08d33d671c4a646d49c351b94",
    "witnesses/9x6_7_0_0.edges": "cbe79baa03574131fe2c1ed7068c2f17a33471fd7d909fd2eee1095590b40b54",
    "witnesses/9x9_8_1_1.edges": "d9dd212b013fea36c56455c36c0d76ba2e00ac5c1bdb1baae1dcc303658a16a3",
    "witnesses/control.edges": "6d9ae99683606646fd9daa3b9dd9bdb1416b5cae704fa1a137143ffccc6f90d3",
    "witnesses/corrupt.edges": "58f67848fbaadf9d1cf3027cc3d12bb05442a86a4dbce0b47805aee8c6b2285d",
    "witnesses/redundant.edges": "55617ade20c19ae3b3fba33b658a64bc650c9f9cd2765f88983f98f7a6699aea",
    "witnesses/six.edges": "a6b96f458c71c3c3b98f67eb7a53cf8730f59ef68c514c1d64a73e089c4e6740",
    "witnesses/square11.edges": "359166913de279edeb60b9bffc18a2d199dbb9130942d729a4161aba59e34960",
    "witnesses/square13.edges": "9f44dd9b4a59c6c00616b2d1f011f4b369afc5b570fae85aa1aed3e288b231b9",
    "witnesses/square15.edges": "1d7cc0faa89c5b847ec711e6f7f78771dc1aabd1e0a7293cc570a024d69c5625",
    "witnesses/square17.edges": "ed1a5b61fa1337215a4aca79c4fb0244baa29d60a36b9be014d4911af4c17178",
    "witnesses/square19.edges": "85ac284652d57e580e73d150ad3d55c3a99f22d242ab8fc06e7ffd589e46cea8",
    "witnesses/square21.edges": "45c83b0b6e684b39819a1df751df173627d8cc86bda196762071da672d289e70",
    "witnesses/square5.edges": "5d74ccc1379f8eb36739b012456211fdd9a8b80b5da48d9641e45a9809db47b8",
    "witnesses/square7.edges": "63afa9c5687c93c3345d52e54c2bed4f91295c421cf6e8c5911766292d232a36",
    "witnesses/square9.edges": "387d15e985b1755456ef9ac730dee8afbe5606d6dd9e83d8f271486580237d2c",
}

EXPECTED_TRACKED_FILES = frozenset(IMMUTABLE_RELEASE_SHA256) | frozenset(
    {
        ".zenodo.json",
        "figures/generate_figure.py",
        "verification/audit.py",
        "verification/formula.py",
        "verification/integrity.py",
        "verification/proof_check.py",
        "verification/verify.py",
        "verification/verify_all.py",
    }
)

EXPECTED_DIRS = frozenset(
    {
        "data",
        "data/sat_logs",
        "figures",
        "paper",
        "verification",
        "witnesses",
    }
)

_FORBIDDEN_TEXT_CHARS = frozenset(
    ("\x00", "\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
)
_STRICT_INT_RE = re.compile(r"^(?:0|-?[1-9][0-9]*)$", re.ASCII)
_ORCID_RE = re.compile(r"^[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]$", re.ASCII)
_SEMVER_TAG_RE = re.compile(r"^v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)$", re.ASCII)
_SHA256_LINE_RE = re.compile(r"^([0-9a-f]{64})  ([^\n]+)$", re.ASCII)
_GIT_SHA1_RE = re.compile(r"^[0-9a-f]{40}$", re.ASCII)
_GIT_OBJ_FANOUT_RE = re.compile(r"^[0-9a-f]{2}$", re.ASCII)
_GIT_OBJ_NAME_RE = re.compile(r"^[0-9a-f]{38}$", re.ASCII)
_GIT_PACK_FILE_RE = re.compile(
    r"^(?:pack-[0-9a-f]{40}\.(?:pack|idx|rev|bitmap|mtimes)|multi-pack-index)$",
    re.ASCII,
)
_GIT_GRAPH_FILE_RE = re.compile(
    r"^(?:commit-graph-chain|graph-[0-9a-f]{40}\.graph)$",
    re.ASCII,
)

_GIT_TOP_ALLOWED_DIRS = frozenset({"branches", "hooks", "info", "logs", "objects", "refs"})
_GIT_TOP_ALLOWED_FILES = frozenset(
    {
        "AUTO_MERGE",
        "COMMIT_EDITMSG",
        "FETCH_HEAD",
        "HEAD",
        "MERGE_HEAD",
        "MERGE_MODE",
        "MERGE_MSG",
        "ORIG_HEAD",
        "config",
        "description",
        "index",
        "packed-refs",
        "shallow",
    }
)
_GIT_OBJECTS_INFO_ALLOWED_FILES = frozenset(
    {"alternates", "commit-graph", "http-alternates", "packs"}
)
_GIT_OBJECTS_INFO_ALLOWED_DIRS = frozenset({"commit-graphs"})

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_PNG_CRITICAL_KNOWN = frozenset({b"IHDR", b"PLTE", b"IDAT", b"IEND"})
_PNG_ALLOWED_BIT_DEPTHS = {
    0: frozenset({1, 2, 4, 8, 16}),
    2: frozenset({8, 16}),
    3: frozenset({1, 2, 4, 8}),
    4: frozenset({8, 16}),
    6: frozenset({8, 16}),
}
_PNG_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
_ADAM7_PASSES = (
    (0, 0, 8, 8),
    (0, 4, 8, 8),
    (4, 0, 8, 4),
    (0, 2, 4, 4),
    (2, 0, 4, 2),
    (0, 1, 2, 2),
    (1, 0, 2, 1),
)


def require(cond, msg):
    """Always-on check independent of Python optimization flags."""
    if not cond:
        raise ValueError(msg)


def require_int(value, name, *, min_val=None, max_val=None):
    """Validate that value is an exact int (rejecting bool) within optional bounds."""
    if type(value) is not int:
        raise ValueError(f"{name} must be an int")
    if min_val is not None and value < min_val:
        raise ValueError(f"{name} below minimum {min_val}")
    if max_val is not None and value > max_val:
        raise ValueError(f"{name} above maximum {max_val}")
    return value


def parse_strict_int(token, name="integer", *, min_val=None, max_val=None):
    """Parse a strict canonical ASCII base-10 integer string (rejects -0, +1, underscores)."""
    if type(token) is not str:
        raise ValueError(f"{name} token must be a string")
    if not token or len(token) > 64 or not _STRICT_INT_RE.fullmatch(token):
        raise ValueError(f"invalid {name} literal")
    val = int(token)
    return require_int(val, name, min_val=min_val, max_val=max_val)


def python_subprocess_cmd(script_path, *args):
    """Build a Python subprocess command propagating -B and -O/-OO flags."""
    cmd = [sys.executable, "-B"]
    if sys.flags.optimize >= 2:
        cmd.append("-OO")
    elif sys.flags.optimize == 1:
        cmd.append("-O")
    cmd.append(str(script_path))
    cmd.extend(str(arg) for arg in args)
    return cmd


def subprocess_env():
    """Return a clean environment dict with bytecode emission disabled."""
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _check_no_surrogates_or_nul(text, label):
    if "\x00" in text:
        raise ValueError(f"NUL byte rejected in {label}")
    for ch in text:
        code = ord(ch)
        if 0xD800 <= code <= 0xDFFF:
            raise ValueError(f"Unpaired UTF-16 surrogate rejected in {label}")


def _validate_raw_path_str(raw_path, label="path"):
    if type(raw_path) is not str:
        raise ValueError(f"{label} must be a raw string")
    if not raw_path:
        raise ValueError(f"{label} must not be empty")
    _check_no_surrogates_or_nul(raw_path, label)
    if "\r" in raw_path or "\n" in raw_path:
        raise ValueError(f"Line break rejected in {label}")


def _is_macos_leading_os_symlink(cur_path, part, st):
    if sys.platform != "darwin" or cur_path != "/" or part not in ("tmp", "var", "etc"):
        return False
    if not stat.S_ISLNK(st.st_mode):
        return False
    try:
        link_target = os.readlink(f"/{part}")
    except OSError as exc:
        raise ValueError(f"Cannot inspect OS symlink /{part}: {exc}") from exc
    if link_target != f"private/{part}":
        return False
    for check_dir in ("/private", f"/private/{part}"):
        try:
            cst = os.lstat(check_dir)
        except OSError as exc:
            raise ValueError(f"Missing OS directory {check_dir}: {exc}") from exc
        if stat.S_ISLNK(cst.st_mode) or not stat.S_ISDIR(cst.st_mode):
            raise ValueError(f"Unexpected non-directory at {check_dir}")
    return True


def _walk_raw_posix_path(raw_path, *, base_dir=None, must_exist=True):
    """Walk raw POSIX path components prior to any lexical collapsing.

    Returns (existing_path, existing_stat, pending_parts, has_trailing_slash).
    """
    _validate_raw_path_str(raw_path, "path")
    has_trailing_slash = raw_path.endswith("/") and raw_path.strip("/") != ""

    if raw_path.startswith("/"):
        cur_path = "/"
        try:
            cur_st = os.lstat(cur_path)
        except OSError as exc:
            raise ValueError(f"Cannot stat root directory: {exc}") from exc
        rest = raw_path[1:]
        raw_parts = rest.split("/") if rest else []
    else:
        if base_dir is None:
            cwd = os.getcwd()
            cur_path = resolve_safe_path(cwd, must_exist=True, expect_dir=True)
        else:
            cur_path = resolve_safe_path(base_dir, must_exist=True, expect_dir=True)
        try:
            cur_st = os.lstat(cur_path)
        except OSError as exc:
            raise ValueError(f"Cannot stat base directory: {exc}") from exc
        raw_parts = raw_path.split("/")

    pending = []
    just_mapped_os_symlink = False

    for idx, part in enumerate(raw_parts):
        is_last = idx == len(raw_parts) - 1
        if part == "":
            if pending:
                if not is_last:
                    raise ValueError("Empty path component rejected in non-existent tail")
                continue
            if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
                raise ValueError(f"Non-directory traversed via slash: {raw_path}")
            continue

        if part == ".":
            if pending:
                raise ValueError(f"Dot component rejected after missing directory: {raw_path}")
            if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
                raise ValueError(f"Non-directory traversed via '.': {raw_path}")
            just_mapped_os_symlink = False
            continue

        if part == "..":
            if pending:
                raise ValueError(f"Parent traversal '..' rejected after missing component: {raw_path}")
            if just_mapped_os_symlink:
                raise ValueError(f"Parent traversal '..' rejected across OS root symlink: {raw_path}")
            if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
                raise ValueError(f"Non-directory traversed via '..': {raw_path}")
            parent = os.path.dirname(cur_path) if cur_path != "/" else "/"
            try:
                parent_st = os.lstat(parent)
            except OSError as exc:
                raise ValueError(f"Cannot stat parent directory: {exc}") from exc
            if stat.S_ISLNK(parent_st.st_mode) or not stat.S_ISDIR(parent_st.st_mode):
                raise ValueError(f"Parent directory is not a real directory: {raw_path}")
            cur_path = parent
            cur_st = parent_st
            continue

        if pending:
            if must_exist:
                raise ValueError(f"Path does not exist: {raw_path}")
            pending.append(part)
            just_mapped_os_symlink = False
            continue

        if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
            raise ValueError(f"Cannot descend into non-directory: {raw_path}")

        nxt_path = f"/{part}" if cur_path == "/" else f"{cur_path}/{part}"
        try:
            nxt_st = os.lstat(nxt_path)
        except FileNotFoundError as exc:
            if must_exist:
                raise ValueError(f"Path does not exist: {raw_path}") from exc
            pending.append(part)
            just_mapped_os_symlink = False
            continue
        except OSError as exc:
            raise ValueError(f"Cannot inspect path component {part!r}: {exc}") from exc

        if stat.S_ISLNK(nxt_st.st_mode):
            if _is_macos_leading_os_symlink(cur_path, part, nxt_st):
                cur_path = f"/private/{part}"
                cur_st = os.lstat(cur_path)
                just_mapped_os_symlink = True
                continue
            raise ValueError(f"Symlink rejected in path: {raw_path}")

        cur_path = nxt_path
        cur_st = nxt_st
        just_mapped_os_symlink = False

    if not pending and has_trailing_slash:
        if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
            raise ValueError(f"Trailing slash rejected on non-directory: {raw_path}")

    return cur_path, cur_st, tuple(pending), has_trailing_slash


def resolve_safe_path(
    raw_path,
    *,
    base_dir=None,
    must_exist=True,
    expect_dir=False,
    expect_file=False,
):
    """Resolve raw POSIX path strictly without following user symlinks or collapsing non-dir traversals."""
    if expect_dir and expect_file:
        raise ValueError("expect_dir and expect_file cannot both be True")
    cur_path, cur_st, pending, has_trailing_slash = _walk_raw_posix_path(
        raw_path, base_dir=base_dir, must_exist=must_exist
    )
    if pending:
        if must_exist:
            raise ValueError(f"Path does not exist: {raw_path}")
        if expect_file and has_trailing_slash:
            raise ValueError(f"Trailing slash rejected for file path: {raw_path}")
        return os.path.join(cur_path, *pending)

    if stat.S_ISLNK(cur_st.st_mode):
        raise ValueError(f"Symlink rejected: {raw_path}")
    if expect_dir and not stat.S_ISDIR(cur_st.st_mode):
        raise ValueError(f"Expected directory: {raw_path}")
    if expect_file:
        if has_trailing_slash:
            raise ValueError(f"Trailing slash rejected on file path: {raw_path}")
        if not stat.S_ISREG(cur_st.st_mode):
            raise ValueError(f"Expected regular file: {raw_path}")
    return cur_path


def resolve_output_dir_plan(raw_path, *, base_dir=None):
    """Resolve an output directory into (existing_ancestor, pending_parts, full_target_path)."""
    cur_path, cur_st, pending, _ = _walk_raw_posix_path(
        raw_path, base_dir=base_dir, must_exist=False
    )
    if stat.S_ISLNK(cur_st.st_mode) or not stat.S_ISDIR(cur_st.st_mode):
        raise ValueError(f"Output directory anchor is not a real directory: {raw_path}")
    full_path = os.path.join(cur_path, *pending) if pending else cur_path
    return cur_path, pending, full_path


def get_repo_root(script_file):
    """Resolve repository root safely from a script inside verification/ or figures/."""
    abs_script = os.path.abspath(str(script_file))
    safe_script = resolve_safe_path(abs_script, must_exist=True, expect_file=True)
    parent_dir = os.path.dirname(safe_script)
    repo_root = os.path.dirname(parent_dir)
    return resolve_safe_path(repo_root, must_exist=True, expect_dir=True)


def read_regular_file_bytes(raw_path, *, max_bytes=DEFAULT_MAX_FILE_BYTES, base_dir=None):
    """Read a regular file non-blockingly with lstat + O_NOFOLLOW|O_NONBLOCK + fstat checks."""
    safe_path = resolve_safe_path(raw_path, base_dir=base_dir, must_exist=True, expect_file=True)
    try:
        st = os.lstat(safe_path)
    except OSError as exc:
        raise ValueError(f"Cannot lstat file {raw_path}: {exc}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise ValueError(f"Not a regular non-symlink file: {raw_path}")
    if max_bytes is not None and st.st_size > max_bytes:
        raise ValueError(f"File exceeds size limit ({max_bytes} bytes): {raw_path}")

    flags = (
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    try:
        fd = os.open(safe_path, flags)
    except OSError as exc:
        raise ValueError(f"Cannot open regular file {raw_path}: {exc}") from exc

    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode):
            raise ValueError(f"Opened descriptor is not a regular file: {raw_path}")
        if (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            raise ValueError(f"File identity changed during open: {raw_path}")
        if max_bytes is not None and fst.st_size > max_bytes:
            raise ValueError(f"File exceeds size limit ({max_bytes} bytes): {raw_path}")

        chunks = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if max_bytes is not None and total > max_bytes:
                raise ValueError(f"File exceeded size limit while reading: {raw_path}")
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _validate_rel_posix(rel_posix):
    if type(rel_posix) is not str or not rel_posix:
        raise ValueError("Relative repository path must be a non-empty string")
    _check_no_surrogates_or_nul(rel_posix, "relative path")
    if rel_posix.startswith("/") or rel_posix.endswith("/") or "\\" in rel_posix:
        raise ValueError(f"Invalid relative POSIX path: {rel_posix}")
    parts = rel_posix.split("/")
    for part in parts:
        if part in ("", ".", ".."):
            raise ValueError(f"Invalid relative path component in {rel_posix}")
    return parts


def read_repo_file_bytes(repo_root, rel_posix, *, bytes_cache=None, max_bytes=DEFAULT_MAX_FILE_BYTES):
    """Read a repository file once, reusing bytes_cache to prevent repeated disk reads."""
    _validate_rel_posix(rel_posix)
    if bytes_cache is not None and rel_posix in bytes_cache:
        data = bytes_cache[rel_posix]
        if max_bytes is not None and len(data) > max_bytes:
            raise ValueError(f"Cached file exceeds size limit: {rel_posix}")
        return data
    full_path = f"{repo_root}/{rel_posix}" if repo_root != "/" else f"/{rel_posix}"
    data = read_regular_file_bytes(full_path, max_bytes=max_bytes)
    if bytes_cache is not None:
        bytes_cache[rel_posix] = data
    return data


def decode_strict_utf8_lf(
    raw,
    *,
    require_trailing_lf=True,
    ascii_only=False,
    label="file",
):
    """Decode raw bytes strictly as UTF-8 LF-only text with no BOM, CR, NUL, or exotic line breaks."""
    if not isinstance(raw, (bytes, bytearray)):
        raise ValueError(f"{label} input must be raw bytes")
    raw_bytes = bytes(raw)
    if (
        raw_bytes.startswith(b"\xef\xbb\xbf")
        or raw_bytes.startswith(b"\xff\xfe")
        or raw_bytes.startswith(b"\xfe\xff")
    ):
        raise ValueError(f"Byte order mark rejected in {label}")
    if b"\x00" in raw_bytes:
        raise ValueError(f"NUL byte rejected in {label}")
    if b"\r" in raw_bytes:
        raise ValueError(f"Carriage return rejected in {label}")
    try:
        text = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid UTF-8 in {label}: {exc}") from exc

    if text.startswith("\ufeff"):
        raise ValueError(f"Unicode BOM rejected in {label}")
    _check_no_surrogates_or_nul(text, label)
    for ch in _FORBIDDEN_TEXT_CHARS:
        if ch in text:
            raise ValueError(f"Forbidden control or line-separator character U+{ord(ch):04X} in {label}")
    if ascii_only and not text.isascii():
        raise ValueError(f"Non-ASCII character rejected in {label}")
    if require_trailing_lf:
        if not text or not text.endswith("\n"):
            raise ValueError(f"Missing required trailing LF in {label}")
    return text


def split_lf_lines(text, *, label="file"):
    """Split strict LF-terminated text into lines without using str.splitlines()."""
    if type(text) is not str:
        raise ValueError(f"{label} must be a string")
    _check_no_surrogates_or_nul(text, label)
    for ch in _FORBIDDEN_TEXT_CHARS:
        if ch in text:
            raise ValueError(f"Forbidden line-separator character U+{ord(ch):04X} in {label}")
    if not text or not text.endswith("\n"):
        raise ValueError(f"Missing trailing LF in {label}")
    return text[:-1].split("\n")


def _validate_json_tree(value, label, depth=0):
    if depth > 64:
        raise ValueError(f"JSON nesting depth exceeded in {label}")
    vtype = type(value)
    if value is None or vtype is bool or vtype is int:
        return
    if vtype is float:
        if not math.isfinite(value):
            raise ValueError(f"Non-finite float in {label}")
        if value == 0.0 and math.copysign(1.0, value) < 0.0:
            raise ValueError(f"Negative zero float in {label}")
        return
    if vtype is str:
        _check_no_surrogates_or_nul(value, label)
        for ch in _FORBIDDEN_TEXT_CHARS:
            if ch in value:
                raise ValueError(f"Forbidden character U+{ord(ch):04X} in JSON string ({label})")
        return
    if vtype is list:
        for item in value:
            _validate_json_tree(item, label, depth + 1)
        return
    if vtype is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(f"Non-string JSON key in {label}")
            _validate_json_tree(key, label, depth + 1)
            _validate_json_tree(item, label, depth + 1)
        return
    raise ValueError(f"Unsupported JSON value type in {label}")


def loads_strict_json(raw, *, label="JSON", require_trailing_lf=True):
    """Single strict JSON parser rejecting NaN/Inf, -0, -0.0, float overflow/underflow, and duplicate keys."""
    if isinstance(raw, (bytes, bytearray)):
        text = decode_strict_utf8_lf(raw, require_trailing_lf=require_trailing_lf, label=label)
    elif type(raw) is str:
        if raw.startswith("\ufeff"):
            raise ValueError(f"BOM rejected in {label}")
        _check_no_surrogates_or_nul(raw, label)
        for ch in _FORBIDDEN_TEXT_CHARS:
            if ch in raw:
                raise ValueError(f"Forbidden character U+{ord(ch):04X} in {label}")
        if require_trailing_lf and (not raw or not raw.endswith("\n")):
            raise ValueError(f"Missing trailing LF in {label}")
        text = raw
    else:
        raise ValueError(f"{label} input must be bytes or str")

    def _reject_constant(token):
        raise ValueError(f"Forbidden JSON constant in {label}: {token!r}")

    def _parse_int(token):
        if token == "-0":
            raise ValueError(f"Negative zero integer rejected in {label}")
        return int(token)

    def _parse_float(token):
        val = float(token)
        if not math.isfinite(val):
            raise ValueError(f"Float overflow rejected in {label}: {token!r}")
        if val == 0.0:
            if math.copysign(1.0, val) < 0.0:
                raise ValueError(f"Negative zero float rejected in {label}: {token!r}")
            mantissa = token.lower().split("e", 1)[0]
            if any(ch in "123456789" for ch in mantissa):
                raise ValueError(f"Float underflow to zero rejected in {label}: {token!r}")
        return val

    def _object_pairs_hook(pairs):
        obj = {}
        for key, val in pairs:
            if key in obj:
                raise ValueError(f"Duplicate JSON key rejected in {label}: {key!r}")
            obj[key] = val
        return obj

    try:
        parsed = json.loads(
            text,
            parse_constant=_reject_constant,
            parse_int=_parse_int,
            parse_float=_parse_float,
            object_pairs_hook=_object_pairs_hook,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON syntax in {label}: {exc}") from exc

    _validate_json_tree(parsed, label)
    return parsed


def dumps_strict_json(obj, *, indent=2, label="JSON"):
    """Serialize JSON strictly with allow_nan=False and trailing LF."""
    _validate_json_tree(obj, label)
    return json.dumps(obj, indent=indent, ensure_ascii=False, allow_nan=False) + "\n"


def validate_orcid(orcid):
    """Validate ASCII ORCID identifier format and ISO 7064 MOD 11-2 checksum."""
    if type(orcid) is not str or not orcid.isascii() or not _ORCID_RE.fullmatch(orcid):
        raise ValueError("Invalid ORCID format")
    digits = orcid.replace("-", "")
    total = 0
    for ch in digits[:15]:
        total = (total + (ord(ch) - 48)) * 2
    remainder = total % 11
    result = (12 - remainder) % 11
    expected_check = "X" if result == 10 else str(result)
    if digits[15] != expected_check:
        raise ValueError("Invalid ORCID ISO 7064 MOD 11-2 checksum")
    return orcid


def validate_zenodo_metadata(raw_bytes):
    """Validate .zenodo.json against a closed schema and verified author ORCID."""
    data = loads_strict_json(raw_bytes, label=".zenodo.json", require_trailing_lf=True)
    require(type(data) is dict, ".zenodo.json root must be a JSON object")

    expected_top_keys = {
        "title",
        "upload_type",
        "version",
        "license",
        "creators",
        "description",
        "keywords",
        "related_identifiers",
    }
    require(set(data.keys()) == expected_top_keys, ".zenodo.json top-level key mismatch")

    for field in ("title", "description"):
        val = data[field]
        require(type(val) is str and len(val.strip()) > 0 and val == val.strip(), f"Invalid .zenodo.json {field}")

    require(data["upload_type"] == "software", ".zenodo.json upload_type must be 'software'")
    require(data["license"] == "MIT", ".zenodo.json license must be 'MIT'")

    version = data["version"]
    require(
        type(version) is str and bool(_SEMVER_TAG_RE.fullmatch(version)) and version == EXPECTED_ZENODO_VERSION,
        f".zenodo.json version must be {EXPECTED_ZENODO_VERSION}",
    )

    creators = data["creators"]
    require(type(creators) is list and len(creators) == 1, ".zenodo.json creators must contain exactly 1 entry")
    creator = creators[0]
    require(type(creator) is dict, ".zenodo.json creator entry must be an object")
    require(
        set(creator.keys()) == {"name", "affiliation", "orcid"},
        ".zenodo.json creator key set mismatch",
    )
    require(creator["name"] == EXPECTED_CREATOR_NAME, ".zenodo.json creator name mismatch")
    require(
        type(creator["affiliation"]) is str and len(creator["affiliation"].strip()) > 0,
        ".zenodo.json creator affiliation invalid",
    )
    orcid = validate_orcid(creator["orcid"])
    require(orcid == EXPECTED_ORCID, ".zenodo.json creator ORCID mismatch")

    keywords = data["keywords"]
    require(type(keywords) is list and len(keywords) > 0, ".zenodo.json keywords must be a non-empty list")
    seen_kw = set()
    for kw in keywords:
        require(type(kw) is str and len(kw.strip()) > 0 and kw == kw.strip(), "Invalid .zenodo.json keyword")
        require(kw not in seen_kw, "Duplicate .zenodo.json keyword")
        seen_kw.add(kw)

    rel_ids = data["related_identifiers"]
    require(type(rel_ids) is list and len(rel_ids) > 0, ".zenodo.json related_identifiers must be non-empty")
    seen_ids = set()
    for entry in rel_ids:
        require(type(entry) is dict, ".zenodo.json related_identifier must be an object")
        require(
            set(entry.keys()) == {"identifier", "relation", "scheme"},
            ".zenodo.json related_identifier key set mismatch",
        )
        ident = entry["identifier"]
        require(
            type(ident) is str
            and ident.isascii()
            and ident.startswith("10.")
            and not any(ch.isspace() for ch in ident),
            "Invalid .zenodo.json DOI identifier",
        )
        require(entry["relation"] == "references", "Invalid .zenodo.json relation")
        require(entry["scheme"] == "doi", "Invalid .zenodo.json scheme")
        require(ident not in seen_ids, "Duplicate .zenodo.json related_identifier")
        seen_ids.add(ident)

    return data


def _paeth_predictor(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_scanlines(raw_scanlines, width, height, color_type, bit_depth, interlace):
    """Verify exact scanline structure and filter bytes; return unfiltered rows for indexed check."""
    channels = _PNG_CHANNELS[color_type]
    bpp_bits = channels * bit_depth
    bpp_bytes = max(1, (bpp_bits + 7) // 8)

    if interlace == 0:
        passes = ((width, height),)
    else:
        passes = []
        for sr, sc, ri, ci in _ADAM7_PASSES:
            pw = (width - sc + ci - 1) // ci if width > sc else 0
            ph = (height - sr + ri - 1) // ri if height > sr else 0
            if pw > 0 and ph > 0:
                passes.append((pw, ph))

    expected_len = 0
    for pw, ph in passes:
        row_bytes = (pw * bpp_bits + 7) // 8
        expected_len += ph * (1 + row_bytes)
    require(len(raw_scanlines) == expected_len, "Decompressed PNG scanline length mismatch")

    offset = 0
    unfiltered_passes = []
    for pw, ph in passes:
        row_bytes = (pw * bpp_bits + 7) // 8
        prev = bytearray(row_bytes)
        pass_rows = []
        for _ in range(ph):
            flt = raw_scanlines[offset]
            require(flt in (0, 1, 2, 3, 4), f"Invalid PNG scanline filter byte: {flt}")
            offset += 1
            src = raw_scanlines[offset : offset + row_bytes]
            offset += row_bytes
            if color_type == 3:
                cur = bytearray(row_bytes)
                if flt == 0:
                    cur[:] = src
                elif flt == 1:
                    for i in range(row_bytes):
                        left = cur[i - bpp_bytes] if i >= bpp_bytes else 0
                        cur[i] = (src[i] + left) & 0xFF
                elif flt == 2:
                    for i in range(row_bytes):
                        cur[i] = (src[i] + prev[i]) & 0xFF
                elif flt == 3:
                    for i in range(row_bytes):
                        left = cur[i - bpp_bytes] if i >= bpp_bytes else 0
                        cur[i] = (src[i] + ((left + prev[i]) >> 1)) & 0xFF
                else:
                    for i in range(row_bytes):
                        left = cur[i - bpp_bytes] if i >= bpp_bytes else 0
                        up = prev[i]
                        up_left = prev[i - bpp_bytes] if i >= bpp_bytes else 0
                        cur[i] = (src[i] + _paeth_predictor(left, up, up_left)) & 0xFF
                prev = cur
                pass_rows.append((pw, cur))
        if color_type == 3:
            unfiltered_passes.append(pass_rows)
    return unfiltered_passes


def _check_indexed_palette_bounds(unfiltered_passes, bit_depth, palette_entries):
    mask = (1 << bit_depth) - 1
    pixels_per_byte = 8 // bit_depth
    for pass_rows in unfiltered_passes:
        for pw, row in pass_rows:
            col = 0
            for byte_val in row:
                for shift_idx in range(pixels_per_byte - 1, -1, -1):
                    if col >= pw:
                        break
                    idx = (byte_val >> (shift_idx * bit_depth)) & mask
                    require(idx < palette_entries, "Indexed PNG pixel exceeds PLTE palette bounds")
                    col += 1


def validate_png_bytes(
    raw_bytes,
    *,
    max_bytes=CANONICAL_PNG_MAX_BYTES,
    expected_size=None,
    expected_color_type=None,
    expected_bit_depth=None,
    require_pillow=False,
):
    """Strictly validate PNG structure, CRCs, chunks, zlib stream, scanlines, and Pillow decode."""
    if not isinstance(raw_bytes, (bytes, bytearray)):
        raise ValueError("PNG payload must be raw bytes")
    data = bytes(raw_bytes)
    require(len(data) >= 33, "PNG payload truncated")
    if max_bytes is not None:
        require(len(data) <= max_bytes, f"PNG exceeds maximum allowed size ({max_bytes} bytes)")
    require(data[:8] == _PNG_MAGIC, "Invalid PNG magic header")

    pos = 8
    total_len = len(data)
    ihdr_seen = False
    plte_seen = False
    idat_seen = False
    idat_finished = False
    iend_seen = False
    palette_entries = 0
    idat_parts = []
    width = height = bit_depth = color_type = interlace = 0

    while pos < total_len:
        require(not iend_seen, "Trailing bytes rejected after PNG IEND chunk")
        require(pos + 12 <= total_len, "Truncated PNG chunk header")
        chunk_len = struct.unpack(">I", data[pos : pos + 4])[0]
        require(chunk_len <= 0x7FFFFFFF, "PNG chunk length exceeds 2^31 - 1")
        ctype = data[pos + 4 : pos + 8]
        for byte_val in ctype:
            is_alpha = (65 <= byte_val <= 90) or (97 <= byte_val <= 122)
            require(is_alpha, "Invalid PNG chunk type syntax")

        body_start = pos + 8
        body_end = body_start + chunk_len
        crc_end = body_end + 4
        require(crc_end <= total_len, "Truncated PNG chunk payload or CRC")
        cdata = data[body_start:body_end]
        expected_crc = struct.unpack(">I", data[body_end:crc_end])[0]
        actual_crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        require(actual_crc == expected_crc, f"PNG CRC32 mismatch in {ctype.decode('ascii')} chunk")
        pos = crc_end

        is_critical = (ctype[0] & 0x20) == 0
        if is_critical and ctype not in _PNG_CRITICAL_KNOWN:
            raise ValueError(f"Unknown critical PNG chunk rejected: {ctype.decode('ascii')}")

        if not ihdr_seen:
            require(ctype == b"IHDR", "First PNG chunk must be IHDR")
            require(chunk_len == 13, "PNG IHDR chunk length must be 13")
            width, height, bit_depth, color_type, compression, flt_method, interlace = struct.unpack(
                ">IIBBBBB", cdata
            )
            require(width > 0 and height > 0, "PNG dimensions must be positive")
            require(width <= 16384 and height <= 16384, "PNG dimensions exceed safety bound")
            require(color_type in _PNG_ALLOWED_BIT_DEPTHS, f"Invalid PNG color type: {color_type}")
            require(
                bit_depth in _PNG_ALLOWED_BIT_DEPTHS[color_type],
                f"Invalid PNG bit depth {bit_depth} for color type {color_type}",
            )
            require(compression == 0, "Invalid PNG compression method")
            require(flt_method == 0, "Invalid PNG filter method")
            require(interlace in (0, 1), "Invalid PNG interlace method")
            ihdr_seen = True
            continue

        require(ctype != b"IHDR", "Duplicate PNG IHDR chunk rejected")

        if ctype == b"PLTE":
            require(not plte_seen, "Duplicate PNG PLTE chunk rejected")
            require(not idat_seen, "PNG PLTE chunk must precede IDAT")
            require(color_type not in (0, 4), "PNG PLTE chunk forbidden on grayscale color types")
            require(chunk_len > 0 and chunk_len % 3 == 0 and chunk_len <= 768, "Invalid PNG PLTE length")
            if color_type == 3:
                max_plte_bytes = 3 * (1 << bit_depth)
                require(chunk_len <= max_plte_bytes, "PNG PLTE length exceeds indexed bit depth cap")
            palette_entries = chunk_len // 3
            plte_seen = True
            continue

        if ctype == b"IDAT":
            require(not idat_finished, "Non-contiguous PNG IDAT chunks rejected")
            idat_seen = True
            idat_parts.append(cdata)
            continue

        if idat_seen:
            idat_finished = True

        if ctype == b"IEND":
            require(chunk_len == 0, "PNG IEND chunk must be empty")
            iend_seen = True

    require(ihdr_seen, "Missing PNG IHDR chunk")
    require(idat_seen, "Missing PNG IDAT chunk")
    require(iend_seen, "Missing PNG IEND chunk")
    require(pos == total_len, "Trailing bytes after PNG IEND chunk")
    if color_type == 3:
        require(plte_seen, "Indexed PNG missing required PLTE chunk")

    if expected_size is not None:
        require((width, height) == expected_size, f"PNG dimensions {(width, height)} != {expected_size}")
    if expected_color_type is not None:
        require(color_type == expected_color_type, f"PNG color_type {color_type} != {expected_color_type}")
    if expected_bit_depth is not None:
        require(bit_depth == expected_bit_depth, f"PNG bit_depth {bit_depth} != {expected_bit_depth}")

    channels = _PNG_CHANNELS[color_type]
    bpp_bits = channels * bit_depth
    if interlace == 0:
        max_raw_len = height * (1 + ((width * bpp_bits + 7) // 8))
    else:
        max_raw_len = 0
        for sr, sc, ri, ci in _ADAM7_PASSES:
            pw = (width - sc + ci - 1) // ci if width > sc else 0
            ph = (height - sr + ri - 1) // ri if height > sr else 0
            if pw > 0 and ph > 0:
                max_raw_len += ph * (1 + ((pw * bpp_bits + 7) // 8))

    compressed = b"".join(idat_parts)
    decomp = zlib.decompressobj()
    try:
        raw_scanlines = decomp.decompress(compressed, max_raw_len + 1)
        tail = decomp.flush()
    except zlib.error as exc:
        raise ValueError(f"Invalid PNG IDAT zlib stream: {exc}") from exc
    require(decomp.eof, "Truncated PNG IDAT zlib stream (missing EOF)")
    require(decomp.unused_data == b"", "Trailing unused data after PNG IDAT zlib stream")
    require(decomp.unconsumed_tail == b"", "PNG IDAT decompression exceeded expected image size")
    raw_scanlines += tail

    unfiltered_passes = _unfilter_scanlines(
        raw_scanlines, width, height, color_type, bit_depth, interlace
    )
    if color_type == 3:
        _check_indexed_palette_bounds(unfiltered_passes, bit_depth, palette_entries)

    pil_image_mod = None
    try:
        from PIL import Image as pil_image_mod
    except ImportError:
        if require_pillow:
            raise ValueError("Pillow is required for PNG verification")

    if pil_image_mod is not None:
        try:
            with pil_image_mod.open(io.BytesIO(data)) as img_v:
                img_v.verify()
            with pil_image_mod.open(io.BytesIO(data)) as img_l:
                img_l.load()
                require(img_l.size == (width, height), "Pillow decoded PNG size mismatch")
                if img_l.mode == "P":
                    require(palette_entries > 0, "Indexed PNG missing palette")
                    for idx in img_l.getdata():
                        require(0 <= idx < palette_entries, "Pillow pixel index out of PLTE range")
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Pillow PNG verification failed: {exc}") from exc

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "interlace": interlace,
        "bytes": len(data),
    }


def _validate_git_ref_name(ref_name):
    """Validate a git ref name strictly against git-check-ref-format rules."""
    if type(ref_name) is not str or not ref_name or not ref_name.isascii():
        raise ValueError("Git ref name must be a non-empty ASCII string")
    if not ref_name.startswith("refs/"):
        raise ValueError(f"Git ref must start with 'refs/': {ref_name}")
    if ref_name.endswith("/") or "//" in ref_name or ".." in ref_name or "@{" in ref_name:
        raise ValueError(f"Malformed git ref name: {ref_name}")
    if ref_name == "@":
        raise ValueError("Invalid git ref '@'")
    for ch in ref_name:
        code = ord(ch)
        if code <= 0x20 or code == 0x7F or ch in "~^:?*[\\":
            raise ValueError(f"Forbidden character in git ref name: {ref_name}")
    parts = ref_name.split("/")
    if len(parts) < 2:
        raise ValueError(f"Git ref must have at least two components: {ref_name}")
    for comp in parts:
        if not comp or comp.startswith(".") or comp.endswith(".") or comp.endswith(".lock"):
            raise ValueError(f"Invalid git ref component in {ref_name}")
    return ref_name


def _raise_walk_error(exc):
    raise ValueError(f"Directory traversal failed: {exc}") from exc


def validate_git_dir(git_dir):
    """Strictly validate a top-level .git directory when present."""
    try:
        gst = os.lstat(git_dir)
    except OSError as exc:
        raise ValueError(f"Cannot inspect .git directory: {exc}") from exc
    if stat.S_ISLNK(gst.st_mode) or not stat.S_ISDIR(gst.st_mode):
        raise ValueError(".git must be a real non-symlink directory")

    try:
        top_entries = sorted(os.listdir(git_dir))
    except OSError as exc:
        raise ValueError(f"Cannot list .git directory: {exc}") from exc

    top_set = set(top_entries)
    for required_entry in ("HEAD", "config", "objects", "refs"):
        require(required_entry in top_set, f".git missing required entry: {required_entry}")

    for name in top_entries:
        full = f"{git_dir}/{name}"
        try:
            st = os.lstat(full)
        except OSError as exc:
            raise ValueError(f"Cannot inspect .git/{name}: {exc}") from exc
        if stat.S_ISLNK(st.st_mode):
            raise ValueError(f"Symlink rejected in .git: .git/{name}")
        if stat.S_ISDIR(st.st_mode):
            require(name in _GIT_TOP_ALLOWED_DIRS, f"Disallowed top-level .git directory: {name}")
        elif stat.S_ISREG(st.st_mode):
            require(name in _GIT_TOP_ALLOWED_FILES, f"Disallowed top-level .git file: {name}")
        else:
            raise ValueError(f"Non-regular entry rejected in .git: .git/{name}")

    head_raw = read_regular_file_bytes(f"{git_dir}/HEAD", max_bytes=4096)
    head_text = decode_strict_utf8_lf(head_raw, require_trailing_lf=True, ascii_only=True, label=".git/HEAD")
    head_val = head_text[:-1]
    if head_val.startswith("ref: "):
        _validate_git_ref_name(head_val[5:])
    else:
        require(bool(_GIT_SHA1_RE.fullmatch(head_val)), "Invalid detached SHA in .git/HEAD")

    cfg_raw = read_regular_file_bytes(f"{git_dir}/config", max_bytes=262144)
    cfg_text = decode_strict_utf8_lf(cfg_raw, require_trailing_lf=False, ascii_only=False, label=".git/config")
    cfg_lines = cfg_text.split("\n")
    require(any(line.strip() == "[core]" for line in cfg_lines), ".git/config missing [core] section")

    for dirpath, dirnames, filenames in os.walk(
        git_dir, topdown=True, onerror=_raise_walk_error, followlinks=False
    ):
        rel_dir = "" if dirpath == git_dir else os.path.relpath(dirpath, git_dir).replace(os.sep, "/")

        for dname in dirnames:
            full_d = f"{dirpath}/{dname}"
            try:
                dst = os.lstat(full_d)
            except OSError as exc:
                raise ValueError(f"Cannot inspect .git subdirectory: {exc}") from exc
            if stat.S_ISLNK(dst.st_mode) or not stat.S_ISDIR(dst.st_mode):
                raise ValueError(f"Symlink or non-directory rejected in .git: {rel_dir}/{dname}")

            sub_rel = f"{rel_dir}/{dname}" if rel_dir else dname
            if rel_dir == "objects":
                require(
                    dname in ("info", "pack") or bool(_GIT_OBJ_FANOUT_RE.fullmatch(dname)),
                    f"Disallowed directory under .git/objects/: {dname}",
                )
            elif rel_dir == "objects/info":
                require(
                    dname in _GIT_OBJECTS_INFO_ALLOWED_DIRS,
                    f"Disallowed directory under .git/objects/info/: {dname}",
                )
            elif rel_dir == "objects/info/commit-graphs":
                raise ValueError(f"Nested directory rejected under .git/objects/info/commit-graphs/: {dname}")
            elif rel_dir == "objects/pack":
                raise ValueError(f"Subdirectory rejected under .git/objects/pack/: {dname}")
            elif rel_dir.startswith("objects/") and len(rel_dir.split("/")) == 2:
                raise ValueError(f"Subdirectory rejected under .git/{rel_dir}/: {dname}")
            elif sub_rel.startswith("refs/"):
                _validate_git_ref_name(sub_rel)

        for fname in filenames:
            lower_name = fname.lower()
            if lower_name.endswith(".py") or lower_name.endswith(".pyc") or lower_name.endswith(".pyo"):
                raise ValueError(f"Python file rejected inside .git: {rel_dir}/{fname}")
            full_f = f"{dirpath}/{fname}"
            try:
                fst = os.lstat(full_f)
            except OSError as exc:
                raise ValueError(f"Cannot inspect .git file: {exc}") from exc
            if stat.S_ISLNK(fst.st_mode) or not stat.S_ISREG(fst.st_mode):
                raise ValueError(f"Symlink or non-regular file rejected in .git: {rel_dir}/{fname}")

            file_rel = f"{rel_dir}/{fname}" if rel_dir else fname
            if rel_dir == "objects":
                raise ValueError(f"Loose file rejected directly under .git/objects/: {fname}")
            elif rel_dir == "objects/info":
                require(
                    fname in _GIT_OBJECTS_INFO_ALLOWED_FILES,
                    f"Disallowed file under .git/objects/info/: {fname}",
                )
            elif rel_dir == "objects/info/commit-graphs":
                require(
                    bool(_GIT_GRAPH_FILE_RE.fullmatch(fname)),
                    f"Disallowed file under .git/objects/info/commit-graphs/: {fname}",
                )
            elif rel_dir == "objects/pack":
                require(
                    bool(_GIT_PACK_FILE_RE.fullmatch(fname)),
                    f"Disallowed file under .git/objects/pack/: {fname}",
                )
            elif rel_dir.startswith("objects/"):
                parts = rel_dir.split("/")
                if len(parts) == 2 and _GIT_OBJ_FANOUT_RE.fullmatch(parts[1]):
                    require(
                        bool(_GIT_OBJ_NAME_RE.fullmatch(fname)),
                        f"Disallowed loose object name under .git/{rel_dir}/: {fname}",
                    )
                else:
                    raise ValueError(f"Unexpected file path under .git/objects: {file_rel}")
            elif file_rel.startswith("refs/"):
                _validate_git_ref_name(file_rel)
                ref_raw = read_regular_file_bytes(full_f, max_bytes=4096)
                ref_text = decode_strict_utf8_lf(
                    ref_raw, require_trailing_lf=True, ascii_only=True, label=f".git/{file_rel}"
                )
                ref_val = ref_text[:-1]
                if ref_val.startswith("ref: "):
                    _validate_git_ref_name(ref_val[5:])
                else:
                    require(bool(_GIT_SHA1_RE.fullmatch(ref_val)), f"Invalid loose ref payload: .git/{file_rel}")


def scan_repo_inventory(repo_root, *, allow_missing_canonical_png=False):
    """Recursively inventory the repository, rejecting symlinks, non-regular files, and surplus entries."""
    safe_root = resolve_safe_path(repo_root, must_exist=True, expect_dir=True)
    found_dirs = set()
    found_files = set()

    for dirpath, dirnames, filenames in os.walk(
        safe_root, topdown=True, onerror=_raise_walk_error, followlinks=False
    ):
        is_root = dirpath == safe_root
        rel_dir = "" if is_root else os.path.relpath(dirpath, safe_root).replace(os.sep, "/")

        if is_root:
            if ".git" in filenames:
                raise ValueError(".git must be a directory, not a file")
            if ".git" in dirnames:
                validate_git_dir(f"{safe_root}/.git")
                dirnames.remove(".git")

        for dname in list(dirnames):
            full_d = f"{dirpath}/{dname}"
            try:
                dst = os.lstat(full_d)
            except OSError as exc:
                raise ValueError(f"Cannot inspect directory {dname}: {exc}") from exc
            if stat.S_ISLNK(dst.st_mode) or not stat.S_ISDIR(dst.st_mode):
                raise ValueError(f"Symlink or non-directory rejected in repository: {dname}")
            sub_rel = f"{rel_dir}/{dname}" if rel_dir else dname
            found_dirs.add(sub_rel)

        for fname in filenames:
            full_f = f"{dirpath}/{fname}"
            try:
                fst = os.lstat(full_f)
            except OSError as exc:
                raise ValueError(f"Cannot inspect file {fname}: {exc}") from exc
            if stat.S_ISLNK(fst.st_mode) or not stat.S_ISREG(fst.st_mode):
                raise ValueError(f"Symlink or non-regular file rejected in repository: {fname}")
            file_rel = f"{rel_dir}/{fname}" if rel_dir else fname
            found_files.add(file_rel)

    extra_dirs = sorted(found_dirs - EXPECTED_DIRS)
    missing_dirs = sorted(EXPECTED_DIRS - found_dirs)
    require(not extra_dirs, f"Surplus repository directories rejected: {extra_dirs}")
    require(not missing_dirs, f"Missing repository directories: {missing_dirs}")

    expected_all = EXPECTED_TRACKED_FILES | {"SHA256SUMS"}
    extra_files = sorted(found_files - expected_all)
    require(not extra_files, f"Surplus repository files rejected: {extra_files}")

    missing_files = set(expected_all - found_files)
    if allow_missing_canonical_png:
        missing_files.discard(CANONICAL_PNG_REL)
    require(not missing_files, f"Missing repository files: {sorted(missing_files)}")

    return found_files


def collect_protected_inodes(repo_root, *, exclude_canonical_png=False):
    """Collect (st_dev, st_ino) for every file and directory inside repo_root (including .git/)."""
    safe_root = resolve_safe_path(repo_root, must_exist=True, expect_dir=True)
    protected = set()
    root_st = os.lstat(safe_root)
    protected.add((root_st.st_dev, root_st.st_ino))

    canonical_abs = f"{safe_root}/{CANONICAL_PNG_REL}"
    for dirpath, dirnames, filenames in os.walk(
        safe_root, topdown=True, onerror=_raise_walk_error, followlinks=False
    ):
        for name in dirnames + filenames:
            full = f"{dirpath}/{name}"
            if exclude_canonical_png and full == canonical_abs:
                continue
            try:
                st = os.lstat(full)
            except OSError as exc:
                raise ValueError(f"Cannot inspect protected path {full}: {exc}") from exc
            protected.add((st.st_dev, st.st_ino))
    return protected


def parse_sha256sums(raw_bytes):
    """Parse SHA256SUMS strictly: sorted, LF-only, exact 64-hex + two spaces + relative POSIX path."""
    text = decode_strict_utf8_lf(raw_bytes, require_trailing_lf=True, ascii_only=True, label="SHA256SUMS")
    lines = split_lf_lines(text, label="SHA256SUMS")
    require(len(lines) > 0, "SHA256SUMS must not be empty")

    entries = {}
    ordered_paths = []
    for idx, line in enumerate(lines, start=1):
        match = _SHA256_LINE_RE.fullmatch(line)
        require(match is not None, f"Malformed SHA256SUMS line {idx}")
        digest, rel_path = match.groups()
        _validate_rel_posix(rel_path)
        require(rel_path not in entries, f"Duplicate SHA256SUMS entry: {rel_path}")
        entries[rel_path] = digest
        ordered_paths.append(rel_path)

    require(ordered_paths == sorted(ordered_paths), "SHA256SUMS entries must be sorted")
    return entries


def verify_release_integrity(
    repo_root,
    *,
    bytes_cache=None,
    allow_missing_canonical_png=False,
    require_pillow=False,
):
    """Verify repository inventory, .git, .zenodo.json, PNG structure, pinned digests, and SHA256SUMS."""
    safe_root = resolve_safe_path(repo_root, must_exist=True, expect_dir=True)
    cache = bytes_cache if bytes_cache is not None else {}

    found_files = scan_repo_inventory(
        safe_root, allow_missing_canonical_png=allow_missing_canonical_png
    )

    for rel in sorted(found_files):
        read_repo_file_bytes(safe_root, rel, bytes_cache=cache)

    validate_zenodo_metadata(cache[".zenodo.json"])

    png_present = CANONICAL_PNG_REL in found_files
    if png_present:
        validate_png_bytes(
            cache[CANONICAL_PNG_REL],
            max_bytes=CANONICAL_PNG_MAX_BYTES,
            expected_size=CANONICAL_PNG_SIZE,
            expected_color_type=CANONICAL_PNG_COLOR_TYPE,
            expected_bit_depth=CANONICAL_PNG_BIT_DEPTH,
            require_pillow=require_pillow,
        )

    for rel, pinned_digest in sorted(IMMUTABLE_RELEASE_SHA256.items()):
        if rel == CANONICAL_PNG_REL and not png_present and allow_missing_canonical_png:
            continue
        actual_digest = hashlib.sha256(cache[rel]).hexdigest()
        require(actual_digest == pinned_digest, f"Pinned release digest mismatch for {rel}")

    manifest = parse_sha256sums(cache["SHA256SUMS"])
    require(
        set(manifest.keys()) == EXPECTED_TRACKED_FILES,
        "SHA256SUMS file set does not match expected repository inventory",
    )
    for rel, expected_digest in sorted(manifest.items()):
        if rel == CANONICAL_PNG_REL and not png_present and allow_missing_canonical_png:
            require(
                expected_digest == IMMUTABLE_RELEASE_SHA256[CANONICAL_PNG_REL],
                "SHA256SUMS canonical figure digest mismatch",
            )
            continue
        actual_digest = hashlib.sha256(cache[rel]).hexdigest()
        require(actual_digest == expected_digest, f"SHA256SUMS digest mismatch for {rel}")

    return {
        "files_verified": len(found_files),
        "immutable_verified": len(IMMUTABLE_RELEASE_SHA256) - (0 if png_present else 1),
        "png_present": png_present,
    }


def atomic_write_in_dir_fd(dir_fd, filename, payload, *, protected_inodes=None, mode=0o644):
    """Atomically stage via O_EXCL and replace filename relative to an open directory fd."""
    if type(filename) is not str or not filename or "/" in filename or filename in (".", ".."):
        raise ValueError("Invalid target filename for dir_fd write")
    _check_no_surrogates_or_nul(filename, "target filename")
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("Payload must be bytes")
    data = bytes(payload)

    try:
        existing_st = os.lstat(filename, dir_fd=dir_fd)
    except FileNotFoundError:
        existing_st = None
    except OSError as exc:
        raise ValueError(f"Cannot inspect target {filename}: {exc}") from exc

    if existing_st is not None:
        if stat.S_ISLNK(existing_st.st_mode) or not stat.S_ISREG(existing_st.st_mode):
            raise ValueError(f"Target {filename} is not a regular non-symlink file")
        if existing_st.st_nlink > 1:
            raise ValueError(f"Refusing to overwrite hardlinked target {filename}")
        if protected_inodes is not None and (existing_st.st_dev, existing_st.st_ino) in protected_inodes:
            raise ValueError(f"Refusing to overwrite protected inode at {filename}")

    tmp_name = f".{filename}.tmp.{os.getpid()}.{secrets.token_hex(8)}"
    open_flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    tmp_fd = None
    created = False
    try:
        tmp_fd = os.open(tmp_name, open_flags, mode, dir_fd=dir_fd)
        created = True
        view = memoryview(data)
        written = 0
        while written < len(view):
            n_written = os.write(tmp_fd, view[written:])
            if n_written <= 0:
                raise OSError("Short write to staging file")
            written += n_written
        os.fsync(tmp_fd)
        os.close(tmp_fd)
        tmp_fd = None
        os.replace(tmp_name, filename, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
        created = False
    finally:
        if tmp_fd is not None:
            os.close(tmp_fd)
        if created:
            try:
                os.unlink(tmp_name, dir_fd=dir_fd)
            except OSError:
                pass


def normalize_alias_component(name):
    """Normalize a single filename/directory component for case and Unicode alias comparison."""
    return unicodedata.normalize("NFC", name).lower()
