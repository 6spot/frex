"""Rex-style crisp, full-size icons from Rex's bundled SymbolsNerdFont.

Uses filled Material Design & Octicon glyphs (larger optical weight and taller
bounding boxes than thin Codicons) so icons read clearly at normal terminal
font sizes. Kept in its own module so upstream frex/icons.py merges cleanly.
Set FREX_ICON_STYLE=classic to keep frex's default Seti/Devicon glyphs.
"""
import os

# Balanced RGB tones legible on both light and dark Rex themes.
_SLATE = (0x6B, 0x76, 0x85)
_FOLDER_COLOR = (0x5B, 0x84, 0xB1)
_BLUE = (0x3B, 0x78, 0xB8)
_TEAL = (0x2B, 0x8F, 0x99)
_GREEN = (0x3B, 0x8E, 0x57)
_AMBER = (0xC0, 0x8A, 0x22)
_ORANGE = (0xD0, 0x6A, 0x36)
_RED = (0xCC, 0x4B, 0x4B)
_PURPLE = (0x85, 0x60, 0xC4)

# Full-size filled glyphs (all verified in Rex's bundled SymbolsNerdFont).
FOLDER = ("\ue5ff", _FOLDER_COLOR)              # custom-folder (1788x1454)
FOLDER_OPEN = ("\ue5fe", _FOLDER_COLOR)         # custom-folder_open (1788x1454)
DEFAULT = ("\U000F0214", _SLATE)                # md-file (1368x1704)

_PY = ("\U000F0320", _BLUE)                     # md-language_python
_JAVA = ("\U000F0B37", _ORANGE)                 # md-language_java
_KT = ("\U000F1219", _PURPLE)                   # md-language_kotlin
_JS = ("\U000F031E", _AMBER)                    # md-language_javascript
_TS = ("\U000F06E6", _BLUE)                     # md-language_typescript
_RUST = ("\U000F1617", _ORANGE)                 # md-language_rust
_LUA = ("\U000F08B1", _BLUE)                    # md-language_lua
_SWIFT = ("\U000F06E5", _ORANGE)                # md-language_swift
_RB = ("\U000F0D2D", _RED)                      # md-language_ruby
_HTML = ("\U000F031D", _ORANGE)                 # md-language_html5
_CSS = ("\U000F031C", _BLUE)                    # md-language_css3
_VUE = ("\U000F0844", _GREEN)                   # md-vuejs

_CODE_BLUE = ("\U000F022E", _BLUE)              # md-file_code
_CODE_TEAL = ("\U000F022E", _TEAL)              # md-file_code
_CODE_PURPLE = ("\U000F022E", _PURPLE)          # md-file_code
_CODE_RED = ("\U000F022E", _RED)                # md-file_code
_CODE_GREEN = ("\U000F022E", _GREEN)            # md-file_code
_CODE_ORANGE = ("\U000F022E", _ORANGE)          # md-file_code

_MARKDOWN = ("\uf48a", _BLUE)                   # oct-markdown (2048x1280, full [M↓] badge)
_NOTE = ("\U000F0219", _SLATE)                  # md-file_document
_DOC = ("\U000F022C", _BLUE)                    # md-file_word
_PDF = ("\U000F0226", _RED)                     # md-file_pdf_box
_BOOK = ("\U000F14F7", _TEAL)                   # md-book_open_variant
_TABLE = ("\U000F0C7E", _GREEN)                 # md-file_table
_EXCEL = ("\U000F021B", _GREEN)                 # md-file_excel
_SLIDES = ("\U000F0227", _ORANGE)               # md-file_powerpoint
_BOARD = ("\U000F0F49", _PURPLE)                # md-draw
_NOTEBOOK = ("\U000F082E", _BLUE)               # md-notebook

_JSON = ("\U000F0626", _AMBER)                  # md-code_json (2048x1536)
_XML = ("\U000F022E", _ORANGE)                  # md-file_code
_CONF = ("\U000F107B", _SLATE)                  # md-file_cog (1699x1876)
_TERM = ("\U000F018D", _GREEN)                  # md-console (1704x1536)
_DB = ("\U000F01BC", _AMBER)                    # md-database
_IMG = ("\U000F021F", _PURPLE)                  # md-file_image
_AUDIO = ("\U000F0223", _PURPLE)                # md-file_music
_ZIP = ("\U000F05C4", _AMBER)                   # md-zip_box
_PKG = ("\U000F03D7", _ORANGE)                  # md-package_variant_closed (1536x1704)
_MODEL = ("\U000F01A6", _TEAL)                  # md-cube (1536x1704)
_BIN = ("\U000F003C", _SLATE)                   # md-archive
_KEY = ("\U000F1184", _AMBER)                   # md-file_key (1368x1704)
_LOCK = ("\U000F0221", _SLATE)                  # md-file_lock (1536x1792)
_GIT = ("\U000F02A2", _ORANGE)                  # md-git (1704x1704)
_DOCKER = ("\U000F0868", _BLUE)                 # md-docker
_LAW = ("\U000F05D1", _SLATE)                   # md-scale_balance (1772x1620)

EXT = {
    # Languages
    ".py": _PY, ".pyi": _PY, ".ipynb": _NOTEBOOK,
    ".java": _JAVA, ".class": _BIN, ".jar": _PKG, ".war": _PKG,
    ".kt": _KT, ".kts": _KT, ".gradle": _KT,
    ".js": _JS, ".mjs": _JS, ".cjs": _JS, ".jsx": _JS,
    ".ts": _TS, ".tsx": _TS, ".mts": _TS,
    ".go": _CODE_TEAL, ".rs": _RUST,
    ".c": _CODE_BLUE, ".h": _CODE_BLUE, ".cc": _CODE_BLUE, ".cpp": _CODE_BLUE,
    ".cxx": _CODE_BLUE, ".hpp": _CODE_BLUE, ".m": _CODE_BLUE,
    ".rb": _RB, ".php": _CODE_PURPLE, ".lua": _LUA,
    ".swift": _SWIFT, ".scala": _CODE_RED, ".sc": _CODE_RED, ".cs": _CODE_PURPLE,
    ".vim": _CODE_GREEN, ".bazel": _CODE_GREEN, ".bzl": _CODE_GREEN, ".star": _CODE_GREEN,
    # Web & data
    ".json": _JSON, ".jsonc": _JSON, ".json5": _JSON,
    ".html": _HTML, ".htm": _HTML, ".vue": _VUE, ".svelte": _CODE_ORANGE,
    ".css": _CSS, ".scss": _CSS, ".sass": _CSS, ".less": _CSS,
    ".xml": _XML, ".xsd": _XML, ".plist": _XML,
    ".sql": _DB, ".db": _DB, ".sqlite": _DB,
    # Shell & config
    ".sh": _TERM, ".bash": _TERM, ".zsh": _TERM, ".fish": _TERM, ".ps1": _TERM,
    ".yml": _CONF, ".yaml": _CONF, ".toml": _CONF, ".ini": _CONF, ".cfg": _CONF,
    ".conf": _CONF, ".properties": _CONF, ".env": _CONF, ".editorconfig": _CONF,
    # Security & locks
    ".pem": _KEY, ".key": _KEY, ".pub": _KEY, ".crt": _KEY, ".cer": _KEY,
    ".p12": _KEY, ".pfx": _KEY, ".jks": _KEY,
    ".lock": _LOCK,
    # Docs & Leaf rich formats
    ".md": _MARKDOWN, ".markdown": _MARKDOWN, ".mdx": _MARKDOWN,
    ".txt": _NOTE, ".log": _NOTE, ".rst": _NOTE,
    ".pdf": _PDF, ".epub": _BOOK,
    ".doc": _DOC, ".docx": _DOC, ".rtf": _DOC,
    ".ppt": _SLIDES, ".pptx": _SLIDES, ".keynote": _SLIDES,
    ".csv": _TABLE, ".tsv": _TABLE, ".xlsx": _EXCEL, ".xls": _EXCEL, ".ods": _EXCEL,
    ".excalidraw": _BOARD,
    # Media, audio, 3D & archives
    ".png": _IMG, ".jpg": _IMG, ".jpeg": _IMG, ".gif": _IMG, ".webp": _IMG,
    ".bmp": _IMG, ".ico": _IMG, ".heic": _IMG, ".tif": _IMG, ".tiff": _IMG, ".svg": _IMG,
    ".mp3": _AUDIO, ".wav": _AUDIO, ".flac": _AUDIO, ".m4a": _AUDIO,
    ".ogg": _AUDIO, ".aac": _AUDIO, ".opus": _AUDIO,
    ".glb": _MODEL, ".gltf": _MODEL, ".obj": _MODEL, ".stl": _MODEL, ".fbx": _MODEL, ".usdz": _MODEL,
    ".zip": _ZIP, ".gz": _ZIP, ".tgz": _ZIP, ".tar": _ZIP, ".bz2": _ZIP, ".xz": _ZIP, ".7z": _ZIP,
    ".bin": _BIN, ".exe": _BIN, ".dylib": _BIN, ".so": _BIN, ".wasm": _BIN,
}

NAME = {
    "Dockerfile": _DOCKER, "docker-compose.yml": _DOCKER, "compose.yaml": _DOCKER,
    ".gitignore": _GIT, ".gitattributes": _GIT, ".gitmodules": _GIT,
    "Makefile": _CONF, "CMakeLists.txt": _CONF, "Justfile": _CONF,
    "BUILD": _CODE_GREEN, "WORKSPACE": _CODE_GREEN, ".bazelrc": _CODE_GREEN, ".bazelversion": _CODE_GREEN,
    "pom.xml": _XML, "package.json": _JSON, "LICENSE": _LAW, "LICENSE.md": _LAW,
    "COPYING": _LAW, "mvnw": _TERM,
}


def enabled() -> bool:
    return os.environ.get("FREX_ICON_STYLE", "rex").lower() != "classic"


def apply(ns: dict) -> None:
    """Overlay the Rex full-size icon set onto frex/icons.py's module namespace."""
    if not enabled():
        return
    ns["FOLDER"] = FOLDER
    ns["FOLDER_OPEN"] = FOLDER_OPEN
    ns["DEFAULT"] = DEFAULT
    ns["_DOCKER"] = _DOCKER
    ns["EXT"].update(EXT)
    ns["NAME"].update(NAME)
