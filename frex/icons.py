"""File type icons: Nerd Font glyphs and their colours.

Rex (like Ghostty, whose core it uses) draws Nerd Font symbols without a
patched font. Each icon is (glyph, (r, g, b)). Both panes draw that exact
colour on truecolor terminals; elsewhere the tree uses the nearest of the
256 terminal colours.
Set FREX_ICONS=0, or icons = false in setup{}, to turn them off.
"""
import os

FOLDER = ("", (0x7A, 0x9E, 0xC2))
FOLDER_OPEN = ("", (0x7A, 0x9E, 0xC2))
DEFAULT = ("", (0x8C, 0x8C, 0x8C))

_PY = ("", (0x3B, 0x7B, 0xBF))
_JAVA = ("", (0xE0, 0x6C, 0x4F))
_KT = ("", (0x9B, 0x6B, 0xDF))
_JS = ("", (0xD9, 0xB4, 0x2C))
_TS = ("", (0x31, 0x78, 0xC6))
_JSON = ("", (0xC9, 0xA2, 0x2C))
_MD = ("", (0x5B, 0x9B, 0xD5))
_HTML = ("", (0xE4, 0x6E, 0x3A))
_CSS = ("", (0x42, 0x9B, 0xD6))
_GO = ("", (0x2B, 0xA8, 0xC8))
_RS = ("", (0xC8, 0x7A, 0x4E))
_C = ("", (0x55, 0x8B, 0xC8))
_CPP = ("", (0x55, 0x8B, 0xC8))
_SH = ("", (0x6A, 0xA8, 0x4F))
_CONF = ("", (0x8C, 0x8C, 0x8C))
_XML = ("", (0xD0, 0x8A, 0x3C))
_LOCK = ("", (0xB8, 0x95, 0x3A))
_IMG = ("", (0xA0, 0x74, 0xC4))
_PDF = ("", (0xD0, 0x4A, 0x4A))
_ZIP = ("", (0xB8, 0x95, 0x3A))
_GIT = ("", (0xE0, 0x5A, 0x3A))
_DOCKER = ("", (0x2F, 0x96, 0xD8))
_RB = ("", (0xCC, 0x34, 0x2D))
_PHP = ("", (0x77, 0x7B, 0xB3))
_LUA = ("", (0x4C, 0x6E, 0xC8))
_SQL = ("", (0xC8, 0x8E, 0x3C))
_SWIFT = ("", (0xF0, 0x60, 0x3A))
_TXT = ("", (0x8C, 0x8C, 0x8C))
_CSV = ("", (0x4E, 0x9A, 0x5A))
_VIM = ("", (0x4E, 0x9A, 0x5A))
_SCALA = ("", (0xD0, 0x4A, 0x4A))
_CS = ("", (0x6A, 0x5A, 0xC8))
_BAZEL = ("", (0x4E, 0x9A, 0x5A))

EXT = {
    ".py": _PY, ".pyi": _PY, ".ipynb": _PY,
    ".java": _JAVA, ".class": _JAVA, ".jar": _JAVA,
    ".kt": _KT, ".kts": _KT,
    ".js": _JS, ".mjs": _JS, ".cjs": _JS, ".jsx": _JS,
    ".ts": _TS, ".tsx": _TS, ".mts": _TS,
    ".json": _JSON, ".jsonc": _JSON, ".json5": _JSON,
    ".md": _MD, ".markdown": _MD, ".mdx": _MD, ".rst": _TXT,
    ".html": _HTML, ".htm": _HTML, ".vue": ("", (0x41, 0xB8, 0x83)), ".svelte": _HTML,
    ".css": _CSS, ".scss": _CSS, ".sass": _CSS, ".less": _CSS,
    ".go": _GO, ".rs": _RS,
    ".c": _C, ".h": _C, ".cc": _CPP, ".cpp": _CPP, ".cxx": _CPP, ".hpp": _CPP, ".m": _C,
    ".sh": _SH, ".bash": _SH, ".zsh": _SH, ".fish": _SH, ".ps1": _SH,
    ".yml": _CONF, ".yaml": _CONF, ".toml": _CONF, ".ini": _CONF, ".cfg": _CONF, ".conf": _CONF,
    ".properties": _CONF, ".env": _CONF, ".editorconfig": _CONF,
    ".xml": _XML, ".xsd": _XML, ".svg": _IMG, ".plist": _XML,
    ".lock": _LOCK,
    ".png": _IMG, ".jpg": _IMG, ".jpeg": _IMG, ".gif": _IMG, ".webp": _IMG, ".bmp": _IMG,
    ".ico": _IMG, ".heic": _IMG, ".tif": _IMG, ".tiff": _IMG,
    ".pdf": _PDF,
    ".zip": _ZIP, ".gz": _ZIP, ".tgz": _ZIP, ".tar": _ZIP, ".bz2": _ZIP, ".xz": _ZIP, ".7z": _ZIP,
    ".rb": _RB, ".php": _PHP, ".lua": _LUA, ".sql": _SQL, ".swift": _SWIFT,
    ".txt": _TXT, ".log": _TXT, ".csv": _CSV, ".tsv": _CSV, ".vim": _VIM,
    ".scala": _SCALA, ".sc": _SCALA, ".cs": _CS,
    ".bazel": _BAZEL, ".bzl": _BAZEL, ".star": _BAZEL,
    ".gradle": _KT,
}
NAME = {
    "Dockerfile": _DOCKER, "docker-compose.yml": _DOCKER, "compose.yaml": _DOCKER,
    ".gitignore": _GIT, ".gitattributes": _GIT, ".gitmodules": _GIT,
    "Makefile": _CONF, "CMakeLists.txt": _CONF, "Justfile": _CONF,
    "BUILD": _BAZEL, "WORKSPACE": _BAZEL, ".bazelrc": _BAZEL, ".bazelversion": _BAZEL,
    "pom.xml": _XML, "package.json": _JSON, "LICENSE": _TXT, "mvnw": _SH,
}


def enabled() -> bool:
    return os.environ.get("FREX_ICONS", "1") not in ("0", "false", "no", "off")


def icon_for(name: str, is_dir: bool = False, is_open: bool = False) -> tuple:
    """(glyph, rgb) for a file or folder name."""
    if is_dir:
        return FOLDER_OPEN if is_open else FOLDER
    hit = NAME.get(name)
    if hit:
        return hit
    if name.startswith("Dockerfile"):
        return _DOCKER
    return EXT.get(os.path.splitext(name)[1].lower(), DEFAULT)


def xterm256(rgb: tuple) -> int:
    """Nearest colour in the 6x6x6 cube of the 256-colour palette."""
    steps = (0, 95, 135, 175, 215, 255)
    idx = [min(range(6), key=lambda i: abs(steps[i] - c)) for c in rgb]
    return 16 + 36 * idx[0] + 6 * idx[1] + idx[2]


import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rex_icons  # noqa: E402
rex_icons.apply(globals())
