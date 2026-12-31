"""Generate figures/diagnostic.png (2400 x 1620 at 300 DPI).

Requires Pillow 11.3+ and Arial or DejaVu Sans.
Note on byte reproducibility: FreeType and Pillow font rasterization can vary
slightly across library versions (for example Pillow 11.3+ versus Pillow 13.x),
so freshly rendered bytes may differ in SHA-256 from the archived v1.0.0 PNG
while matching dimensions (2400 x 1620), color type (RGB, 8-bit), DPI, size
limit (<= 150 KB), and all structural PNG checks.

Run from the repository root:
    python3 figures/generate_figure.py
    python3 figures/generate_figure.py --check-only
    python3 figures/generate_figure.py --selftest
    python3 figures/generate_figure.py --output-dir /path/to/external_dir
"""
import sys

sys.dont_write_bytecode = True

from collections import Counter
import hashlib
import io
import itertools
import os
import stat
import struct
from tempfile import TemporaryDirectory
import zlib

_ROOT_RAW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_VERIF_DIR = f"{_ROOT_RAW}/verification"
if _VERIF_DIR not in sys.path:
    sys.path.insert(0, _VERIF_DIR)

from PIL import Image, ImageDraw, ImageFont

from integrity import (
    CANONICAL_PNG_BIT_DEPTH,
    CANONICAL_PNG_COLOR_TYPE,
    CANONICAL_PNG_MAX_BYTES,
    CANONICAL_PNG_REL,
    CANONICAL_PNG_SIZE,
    IMMUTABLE_RELEASE_SHA256,
    atomic_write_in_dir_fd,
    collect_protected_inodes,
    decode_strict_utf8_lf,
    get_repo_root,
    loads_strict_json,
    normalize_alias_component,
    read_regular_file_bytes,
    read_repo_file_bytes,
    require,
    require_int,
    resolve_output_dir_plan,
    resolve_safe_path,
    split_lf_lines,
    validate_orcid,
    validate_png_bytes,
    verify_release_integrity,
)
from verify import parse_coloring

ROOT = get_repo_root(__file__)
WITNESS_9_REL = "witnesses/square9.edges"
CANONICAL_PNG_NAME = "diagnostic.png"


def load_font(size, bold):
    require_int(size, "size", min_val=1)
    require(type(bold) is bool, "bold must be a bool")
    candidates = (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise RuntimeError("Install Arial or DejaVu Sans to render diagnostic.png")


def compute_distance_counts(n):
    require_int(n, "n", min_val=3)
    hist = Counter()
    size = n * n
    for s in range(size):
        sx, sy = divmod(s, n)
        for t in range(s + 1, size):
            tx, ty = divmod(t, n)
            dx = abs(sx - tx)
            dy = abs(sy - ty)
            d = min(dx, n - dx) + min(dy, n - dy)
            hist[d] += 1
    return [hist[i] for i in range(1, n)]


def render_diagnostic_png_bytes(witness_lines):
    """Render figures/diagnostic.png in memory from strictly validated witness lines."""
    graph = parse_coloring(9, 9, 8, witness_lines)
    edges = {}
    for u, adj in enumerate(graph):
        for v, bit in adj.items():
            if u < v:
                color = bit.bit_length() - 1
                edges[(u, v)] = color

    h = [edges[tuple(sorted((i * 9, ((i + 1) % 9) * 9)))] for i in range(9)]
    v = [edges[(i * 9, i * 9 + 8)] for i in range(9)]
    counts = compute_distance_counts(9)
    require(len(counts) == 8 and sum(counts) == 3240, "Distance histogram invariant failed")

    img = Image.new("RGB", CANONICAL_PNG_SIZE, "white")
    draw = ImageDraw.Draw(img)
    ink = "#102740"
    muted = "#42586D"
    teal = "#007B78"

    def label(x, y, text, size=42, color=ink, bold=False, anchor="lm"):
        draw.text((x, y), str(text), font=load_font(size, bold), fill=color, anchor=anchor)

    label(120, 105, "Rainbow geodesics on the 9 x 9 torus", 82, ink, True)
    label(120, 207, "81 vertices     /     162 edges     /     Diameter 8     /     8 colors", 48, muted)
    draw.line((120, 286, 2280, 286), fill="#B4C6D3", width=4)

    label(120, 362, "A    Two color choices at each level", 53, ink, True)
    label(120, 439, "Level t = x - y modulo 9.   H increases x by 1.   V decreases y by 1.", 43, muted)

    palette = ["#28547D", "#905328", "#58773B", "#953B68", "#007B78", "#654D8F", "#A83625", "#47505C"]
    route = next(
        p
        for p in itertools.product("HV", repeat=8)
        if p.count("H") == 4 and len({(h if z == "H" else v)[i] for i, z in enumerate(p)}) == 8
    )

    for j, row_name in enumerate(["Level", "H", "V"]):
        label(125, 537 + j * 107, row_name, 44, muted, j > 0)

    for i in range(9):
        x = 415 + 214 * i
        label(x, 537, i, 43, muted, False, "mm")
        for j, word in enumerate([h, v]):
            y = 644 + 107 * j
            if i < 8 and route[i] == "HV"[j]:
                draw.rounded_rectangle((x - 103, y - 52, x + 103, y + 52), 15, fill=ink)
            draw.rounded_rectangle(
                (x - 94, y - 43, x + 94, y + 43),
                9,
                fill=palette[word[i]],
                outline="white",
                width=4,
            )
            label(x, y, word[i], 49, "white", True, "mm")

    label(120, 876, "Outlined choices give a shortest path from (0, 0) to (4, 5) using each color once.", 43, muted)
    draw.line((120, 949, 2280, 949), fill="#B4C6D3", width=4)

    label(120, 1024, "B    Verified unordered pairs by distance", 53, ink, True)
    label(2280, 1024, "3,240 of 3,240", 49, teal, True, "rm")

    for i, c in enumerate(counts):
        x = 255 + i * 268
        height = round(270 * c / max(counts))
        draw.rectangle((x - 92, 1432 - height, x + 92, 1432), fill=teal if i != 7 else ink)
        label(x, 1390 - height, f"{c:,}", 43, ink, True, "mm")
        label(x, 1490, i + 1, 44, muted, False, "mm")

    draw.line((120, 1433, 2280, 1433), fill=ink, width=3)
    label(1200, 1565, "Shortest distance in edges", 43, muted, False, "mm")

    buf = io.BytesIO()
    img.save(buf, format="PNG", dpi=(300, 300), optimize=True)
    return buf.getvalue()


class OutputDirBinding:
    """Validated, fd-bound output target with containment, alias, and protected-inode safety."""

    def __init__(self, repo_root, raw_output_dir=None):
        self.repo_root = resolve_safe_path(repo_root, must_exist=True, expect_dir=True)
        self.raw_output_dir = raw_output_dir
        self.anchor_fd = None
        self.anchor_id = None
        self.anchor_path = None
        self.pending_parts = ()
        self.target_dir_path = None
        self.is_canonical_output = False
        self.protected_inodes = frozenset()

    def _open_dir_fd(self, path_str):
        flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        try:
            st_before = os.lstat(path_str)
        except OSError as exc:
            raise ValueError(f"Cannot lstat directory {path_str}: {exc}") from exc
        if stat.S_ISLNK(st_before.st_mode) or not stat.S_ISDIR(st_before.st_mode):
            raise ValueError(f"Target anchor is not a real directory: {path_str}")
        try:
            fd = os.open(path_str, flags)
        except OSError as exc:
            raise ValueError(f"Cannot open directory descriptor for {path_str}: {exc}") from exc
        try:
            fst = os.fstat(fd)
            if not stat.S_ISDIR(fst.st_mode):
                raise ValueError(f"Opened anchor is not a directory: {path_str}")
            if (fst.st_dev, fst.st_ino) != (st_before.st_dev, st_before.st_ino):
                raise ValueError(f"Directory identity changed during bind: {path_str}")
            return fd, (fst.st_dev, fst.st_ino)
        except Exception:
            os.close(fd)
            raise

    def __enter__(self):
        raw_target = (
            f"{self.repo_root}/figures"
            if self.raw_output_dir is None
            else self.raw_output_dir
        )
        existing_ancestor, pending_parts, full_target = resolve_output_dir_plan(raw_target)
        fd, fid = self._open_dir_fd(existing_ancestor)
        self.anchor_fd = fd
        self.anchor_id = fid
        self.anchor_path = existing_ancestor
        self.pending_parts = pending_parts
        self.target_dir_path = full_target

        try:
            in_repo = False
            rel_existing = []
            probe = existing_ancestor
            while True:
                if os.path.samefile(probe, self.repo_root):
                    in_repo = True
                    break
                parent = os.path.dirname(probe)
                if parent == probe:
                    break
                rel_existing.append(os.path.basename(probe))
                probe = parent
            rel_existing.reverse()

            if in_repo:
                all_rel = tuple(rel_existing) + tuple(pending_parts)
                norm_rel = tuple(normalize_alias_component(p) for p in all_rel)
                if any(comp == ".git" for comp in norm_rel):
                    raise ValueError("Refusing output inside .git directory")
                if norm_rel != ("figures",):
                    raise ValueError(f"Refusing non-canonical in-repo output directory: {raw_target}")

                self.is_canonical_output = True
                canonical_dir = f"{self.repo_root}/figures"
                new_fd, new_id = self._open_dir_fd(canonical_dir)
                os.close(self.anchor_fd)
                self.anchor_fd = new_fd
                self.anchor_id = new_id
                self.anchor_path = canonical_dir
                self.pending_parts = ()
                self.target_dir_path = canonical_dir
            else:
                repo_parent = os.path.dirname(self.repo_root)
                repo_base_norm = normalize_alias_component(os.path.basename(self.repo_root))
                if pending_parts and os.path.samefile(existing_ancestor, repo_parent):
                    if normalize_alias_component(pending_parts[0]) == repo_base_norm:
                        raise ValueError("Refusing aliased path descending into repository")
                for comp in [p for p in existing_ancestor.split("/") if p] + list(pending_parts):
                    if normalize_alias_component(comp) == ".git":
                        raise ValueError("Refusing output directory inside .git")
                self.is_canonical_output = False

            self.protected_inodes = frozenset(
                collect_protected_inodes(
                    self.repo_root, exclude_canonical_png=self.is_canonical_output
                )
            )

            if not self.is_canonical_output and self.anchor_id in self.protected_inodes:
                raise ValueError("Output anchor matches protected repository inode")

            if not self.pending_parts:
                self._inspect_existing_target_dir(self.anchor_fd)
        except Exception:
            self.close()
            raise

        return self

    def _inspect_existing_target_dir(self, dir_fd):
        target_norm = normalize_alias_component(CANONICAL_PNG_NAME)
        for entry in os.listdir(dir_fd):
            if normalize_alias_component(entry) != target_norm:
                continue
            if self.is_canonical_output and entry != CANONICAL_PNG_NAME:
                raise ValueError(f"Non-canonical figure filename alias present: {entry}")
            try:
                est = os.lstat(entry, dir_fd=dir_fd)
            except OSError as exc:
                raise ValueError(f"Cannot inspect existing output entry {entry}: {exc}") from exc
            if stat.S_ISLNK(est.st_mode) or not stat.S_ISREG(est.st_mode):
                raise ValueError(f"Existing output target is not a regular non-symlink file: {entry}")
            if est.st_nlink > 1:
                raise ValueError(f"Existing output target is hardlinked: {entry}")
            if (est.st_dev, est.st_ino) in self.protected_inodes:
                raise ValueError(f"Existing output target aliases a protected repository file: {entry}")

    def publish(self, payload):
        """Create pending subdirectories relative to anchor_fd and atomically publish diagnostic.png."""
        require(self.anchor_fd is not None, "Output binding is closed")
        cur_st = os.fstat(self.anchor_fd)
        require((cur_st.st_dev, cur_st.st_ino) == self.anchor_id, "Bound anchor directory changed")

        opened_fds = []
        cur_fd = self.anchor_fd
        dir_flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        try:
            for part in self.pending_parts:
                try:
                    os.mkdir(part, 0o755, dir_fd=cur_fd)
                except FileExistsError:
                    pass
                next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
                opened_fds.append(next_fd)
                nxt_st = os.fstat(next_fd)
                if not stat.S_ISDIR(nxt_st.st_mode):
                    raise ValueError(f"Created output component is not a directory: {part}")
                if (nxt_st.st_dev, nxt_st.st_ino) in self.protected_inodes:
                    raise ValueError("Output directory aliases a protected repository inode")
                cur_fd = next_fd

            self._inspect_existing_target_dir(cur_fd)
            atomic_write_in_dir_fd(
                cur_fd,
                CANONICAL_PNG_NAME,
                payload,
                protected_inodes=self.protected_inodes,
                mode=0o644,
            )
        finally:
            for fd in reversed(opened_fds):
                os.close(fd)

        return f"{self.target_dir_path}/{CANONICAL_PNG_NAME}"

    def close(self):
        if self.anchor_fd is not None:
            os.close(self.anchor_fd)
            self.anchor_fd = None

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


def _make_png_chunk(ctype, cdata):
    crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
    return struct.pack(">I", len(cdata)) + ctype + cdata + struct.pack(">I", crc)


def _build_minimal_png(
    width=2,
    height=2,
    bit_depth=8,
    color_type=2,
    *,
    plte=None,
    raw_scanlines=None,
    extra_chunks_before_idat=(),
    extra_chunks_between_idat=(),
    extra_chunks_after_idat=(),
    trailing_after_zlib=b"",
    truncate_zlib=False,
    iend_payload=b"",
    trailing_after_iend=b"",
    corrupt_crc=False,
):
    ihdr = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0)
    if raw_scanlines is None:
        if color_type == 2:
            raw_scanlines = b"".join(b"\x00" + b"\x11\x22\x33" * width for _ in range(height))
        elif color_type == 3:
            raw_scanlines = b"".join(b"\x00" + b"\x00" * width for _ in range(height))
        elif color_type == 0:
            raw_scanlines = b"".join(b"\x00" + b"\x7f" * width for _ in range(height))
        else:
            raw_scanlines = b"".join(b"\x00" + b"\x7f\xff" * width for _ in range(height))

    comp = zlib.compress(raw_scanlines)
    if truncate_zlib:
        comp = comp[:-4]
    comp += trailing_after_zlib

    parts = [b"\x89PNG\r\n\x1a\n", _make_png_chunk(b"IHDR", ihdr)]
    if plte is not None:
        parts.append(_make_png_chunk(b"PLTE", plte))
    for ct, cd in extra_chunks_before_idat:
        parts.append(_make_png_chunk(ct, cd))

    if extra_chunks_between_idat:
        mid = max(1, len(comp) // 2)
        parts.append(_make_png_chunk(b"IDAT", comp[:mid]))
        for ct, cd in extra_chunks_between_idat:
            parts.append(_make_png_chunk(ct, cd))
        parts.append(_make_png_chunk(b"IDAT", comp[mid:]))
    else:
        parts.append(_make_png_chunk(b"IDAT", comp))

    for ct, cd in extra_chunks_after_idat:
        parts.append(_make_png_chunk(ct, cd))

    parts.append(_make_png_chunk(b"IEND", iend_payload))
    if trailing_after_iend:
        parts.append(trailing_after_iend)
    blob = bytearray(b"".join(parts))
    if corrupt_crc:
        blob[-1] ^= 0xFF
    return bytes(blob)


def _expect_value_error(fn, label):
    try:
        fn()
    except ValueError:
        return
    raise ValueError(f"Selftest failed to reject: {label}")


def run_selftest():
    """Run isolated self-tests for PNG validation, JSON, ORCID, path safety, and output binding."""
    valid_rgb = _build_minimal_png(2, 2, 8, 2)
    validate_png_bytes(valid_rgb, require_pillow=True)

    valid_idx = _build_minimal_png(2, 2, 8, 3, plte=b"\xff\x00\x00\x00\xff\x00")
    validate_png_bytes(valid_idx, require_pillow=True)

    _expect_value_error(lambda: validate_png_bytes(b"NOTAPNG" + valid_rgb[7:], require_pillow=True), "bad magic")
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(corrupt_crc=True), require_pillow=True),
        "bad CRC32",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(extra_chunks_before_idat=[(b"iD1T", b"")]), require_pillow=True
        ),
        "bad chunk type syntax",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(
                extra_chunks_before_idat=[(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0))]
            ),
            require_pillow=True,
        ),
        "duplicate IHDR",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(extra_chunks_before_idat=[(b"ABCD", b"x")]), require_pillow=True
        ),
        "unknown critical chunk",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(2, 2, 8, 0, plte=b"\x00\x00\x00"), require_pillow=True
        ),
        "PLTE on grayscale color_type 0",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(2, 2, 8, 4, plte=b"\x00\x00\x00"), require_pillow=True
        ),
        "PLTE on grayscale+alpha color_type 4",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(2, 2, 1, 3, plte=b"\x00\x00\x00" * 3, raw_scanlines=b"\x00\x00\x00\x00"),
            require_pillow=True,
        ),
        "PLTE exceeding 3*(1<<bit_depth)",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(extra_chunks_between_idat=[(b"tEXt", b"k\x00v")]), require_pillow=True
        ),
        "non-contiguous IDAT",
    )
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(truncate_zlib=True), require_pillow=True),
        "truncated zlib stream",
    )
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(trailing_after_zlib=b"X"), require_pillow=True),
        "unused_data after zlib stream",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(raw_scanlines=b"\x05" + b"\x00" * 6 + b"\x00" + b"\x00" * 6),
            require_pillow=True,
        ),
        "invalid scanline filter byte",
    )
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(raw_scanlines=b"\x00\x00"), require_pillow=True),
        "wrong scanline length",
    )
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(iend_payload=b"x"), require_pillow=True),
        "non-empty IEND",
    )
    _expect_value_error(
        lambda: validate_png_bytes(_build_minimal_png(trailing_after_iend=b"\x00"), require_pillow=True),
        "trailing bytes after IEND",
    )
    _expect_value_error(
        lambda: validate_png_bytes(valid_rgb, max_bytes=10, require_pillow=True),
        "max_bytes cap",
    )
    _expect_value_error(
        lambda: validate_png_bytes(
            _build_minimal_png(
                2,
                2,
                8,
                3,
                plte=b"\xff\x00\x00",
                raw_scanlines=b"\x00\x00\x01\x00\x00\x00",
            ),
            require_pillow=True,
        ),
        "indexed pixel out of PLTE bounds",
    )

    # Strict JSON & ORCID checks.
    require(validate_orcid("0009-0002-3379-4540") == "0009-0002-3379-4540", "valid ORCID failed")
    _expect_value_error(lambda: validate_orcid("0009-0002-3379-4541"), "bad ORCID checksum")
    for bad_json in (
        b'{"a": NaN}\n',
        b'{"a": Infinity}\n',
        b'{"a": -0}\n',
        b'{"a": -0.0}\n',
        b'{"a": 1e400}\n',
        b'{"a": 1e-400}\n',
        b'{"a": 1, "a": 2}\n',
        b"\xef\xbb\xbf{}\n",
        b"{}\r\n",
        b"{}",
    ):
        _expect_value_error(lambda b=bad_json: loads_strict_json(b), f"bad json {bad_json!r}")

    # Raw-path, FIFO, symlink, and containment checks in isolated temp dir.
    with TemporaryDirectory() as tmp:
        safe_tmp = resolve_safe_path(tmp, must_exist=True, expect_dir=True)
        real_dir = f"{safe_tmp}/real_dir"
        os.mkdir(real_dir)
        reg_file = f"{safe_tmp}/reg.txt"
        with open(reg_file, "wb") as fh:
            fh.write(b"ok\n")
        sym_dir = f"{safe_tmp}/sym_dir"
        os.symlink(real_dir, sym_dir)
        fifo_path = f"{safe_tmp}/pipe"
        os.mkfifo(fifo_path)

        _expect_value_error(lambda: resolve_safe_path(f"{sym_dir}/../real_dir"), "sym/../dir")
        _expect_value_error(lambda: resolve_safe_path(f"{reg_file}/../real_dir"), "file/../dir")
        _expect_value_error(lambda: resolve_safe_path(f"{reg_file}/."), "file/.")
        _expect_value_error(lambda: resolve_safe_path(f"{reg_file}/"), "file/")
        _expect_value_error(lambda: read_regular_file_bytes(fifo_path), "FIFO non-blocking reject")
        _expect_value_error(lambda: OutputDirBinding(ROOT, f"{ROOT}/.git").__enter__(), ".git output")
        _expect_value_error(lambda: OutputDirBinding(ROOT, f"{ROOT}/witnesses").__enter__(), "in-repo non-canonical")
        _expect_value_error(lambda: OutputDirBinding(ROOT, sym_dir).__enter__(), "symlink output dir")
        _expect_value_error(lambda: OutputDirBinding(ROOT, fifo_path).__enter__(), "FIFO output dir")

        mini_repo = f"{safe_tmp}/mini_repo"
        os.mkdir(mini_repo)
        os.mkdir(f"{mini_repo}/figures")
        sentinel = f"{mini_repo}/sentinel.txt"
        with open(sentinel, "wb") as fh:
            fh.write(b"sentinel\n")
        hardlink_dir = f"{safe_tmp}/hl_out"
        os.mkdir(hardlink_dir)
        os.link(sentinel, f"{hardlink_dir}/{CANONICAL_PNG_NAME}")
        _expect_value_error(
            lambda: OutputDirBinding(mini_repo, hardlink_dir).__enter__(),
            "hardlink to protected file",
        )
        with open(sentinel, "rb") as fh:
            require(fh.read() == b"sentinel\n", "sentinel modified during rejected bind")

    print("SELFTEST OK: PNG, JSON, ORCID, path resolution, FIFO, and output-binding checks passed")


def _parse_cli(argv):
    check_only = False
    selftest = False
    output_dir = None
    idx = 0
    while idx < len(argv):
        arg = argv[idx]
        if arg == "--check-only":
            check_only = True
            idx += 1
        elif arg == "--selftest":
            selftest = True
            idx += 1
        elif arg in ("-o", "--output-dir"):
            if idx + 1 >= len(argv):
                raise ValueError(f"Missing directory argument after {arg}")
            if output_dir is not None:
                raise ValueError("Duplicate output directory option")
            output_dir = argv[idx + 1]
            idx += 2
        elif arg.startswith("--output-dir="):
            if output_dir is not None:
                raise ValueError("Duplicate output directory option")
            output_dir = arg[len("--output-dir=") :]
            idx += 1
        else:
            raise ValueError(f"Unrecognized argument: {arg}")

    if selftest and (check_only or output_dir is not None):
        raise ValueError("--selftest cannot be combined with --check-only or --output-dir")
    return check_only, selftest, output_dir


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    check_only, selftest, raw_output_dir = _parse_cli(args)

    if selftest:
        run_selftest()
        return

    # 1. Validate & bind output directory BEFORE preflight and BEFORE rendering.
    with OutputDirBinding(ROOT, raw_output_dir) as binding:
        # 2. Preflight release integrity (allow missing canonical PNG ONLY during canonical regeneration).
        bytes_cache = {}
        allow_missing_png = binding.is_canonical_output and (not check_only)
        verify_release_integrity(
            ROOT,
            bytes_cache=bytes_cache,
            allow_missing_canonical_png=allow_missing_png,
            require_pillow=True,
        )

        # 3. Single-read witness input from bytes_cache and render PNG in memory.
        raw_witness = read_repo_file_bytes(ROOT, WITNESS_9_REL, bytes_cache=bytes_cache)
        witness_text = decode_strict_utf8_lf(
            raw_witness, require_trailing_lf=True, ascii_only=True, label=WITNESS_9_REL
        )
        witness_lines = split_lf_lines(witness_text, label=WITNESS_9_REL)
        rendered_bytes = render_diagnostic_png_bytes(witness_lines)

        # 4. Full PNG structural + Pillow validation on rendered bytes.
        png_info = validate_png_bytes(
            rendered_bytes,
            max_bytes=CANONICAL_PNG_MAX_BYTES,
            expected_size=CANONICAL_PNG_SIZE,
            expected_color_type=CANONICAL_PNG_COLOR_TYPE,
            expected_bit_depth=CANONICAL_PNG_BIT_DEPTH,
            require_pillow=True,
        )
        rendered_sha = hashlib.sha256(rendered_bytes).hexdigest()
        pinned_sha = IMMUTABLE_RELEASE_SHA256[CANONICAL_PNG_REL]
        repro_note = (
            "matches pinned v1.0.0 SHA-256"
            if rendered_sha == pinned_sha
            else f"valid PNG ({png_info['bytes']:,} bytes; Pillow rasterizer SHA-256 {rendered_sha[:12]} differs from v1.0.0 {pinned_sha[:12]})"
        )

        if check_only:
            print(
                f"CHECK OK: {CANONICAL_PNG_REL} verified; in-memory render {repro_note}"
            )
            return

        # 5. Atomic dir_fd publish.
        written_path = binding.publish(rendered_bytes)
        display_path = (
            CANONICAL_PNG_REL
            if binding.is_canonical_output
            else written_path
        )
        print(f"Wrote {display_path} ({len(rendered_bytes):,} bytes; {repro_note})")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as exc:
        sys.exit(f"ERROR: {exc}")
