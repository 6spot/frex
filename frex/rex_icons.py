"""Rex-style crisp outline icons (Codicons from Rex's bundled SymbolsNerdFont).

Kept in its own module so upstream frex/icons.py updates merge cleanly.
Set FREX_ICON_STYLE=classic to keep frex's default Seti/Devicon glyphs.
"""
import os

# Muted, balanced RGB tones that stay legible on both light and dark Rex themes.
_SLATE = (0x6B, 0x76, 0x85)
_FOLDER_COLOR = (0x5B, 0x82, 0xA8)
_BLUE = (0x3B, 0x78, 0xB8)
_TEAL = (0x2F, 0x8C, 0x94)
_GREEN = (0x3D, 0x8B, 0x57)
_AMBER = (0xB5, 0x84, 0x24)
_ORANGE = (0xC4, 0x6A, 0x38)
_RED = (0xC2, 0x4E, 0x4E)
_PURPLE = (0x7F, 0x5E, 0xB8)

# Uniform linear Codicon glyphs (all present in Rex's bundled SymbolsNerdFont).
FOLDER = ("\uea83", _FOLDER_COLOR)        # cod-folder
FOLDER_OPEN = ("\ueaf7", _FOLDER_COLOR)   # cod-folder_opened
DEFAULT = ("\uea7b", _SLATE)              # cod-file

_CODE_BLUE = ("\ueae9", _BLUE)            # cod-file_code
_CODE_TEAL = ("\ueae9", _TEAL)            # cod-file_code
_CODE_AMBER = ("\ueae9", _AMBER)          # cod-file_code
_CODE_ORANGE = ("\ueae9", _ORANGE)        # cod-file_code
_CODE_RED = ("\ueae9", _RED)              # cod-file_code
_CODE_PURPLE = ("\ueae9", _PURPLE)        # cod-file_code
_CODE_GREEN = ("\ueae9", _GREEN)          # cod-file_code

_MARKDOWN = ("\ueb1d", _BLUE)             # cod-markdown
_NOTE = ("\ueb26", _SLATE)                # cod-note
_DOC = ("\ueb26", _BLUE)                  # cod-note
_PDF = ("\ueaeb", _RED)                   # cod-file_pdf
_BOOK = ("\ueaa4", _TEAL)                 # cod-book
_TABLE = ("\uebb7", _GREEN)               # cod-table
_SLIDES = ("\ueb2f", _ORANGE)             # cod-preview
_BOARD = ("\uea73", _PURPLE)              # cod-edit
_NOTEBOOK = ("\uebaf", _BLUE)             # cod-notebook

_JSON = ("\ueb0f", _AMBER)                # cod-json
_WEB = ("\ueb01", _ORANGE)                # cod-globe
_STYLE = ("\ueb5c", _BLUE)                # cod-symbol_color
_XML = ("\ueac4", _ORANGE)                # cod-code
_CONF = ("\ueb51", _SLATE)                # cod-settings_gear
_TERM = ("\uea85", _GREEN)                # cod-terminal
_DB = ("\ueace", _AMBER)                  # cod-database
_IMG = ("\ueaea", _PURPLE)                # cod-file_media
_AUDIO = ("\uec1b", _PURPLE)              # cod-music
_ZIP = ("\ueaef", _AMBER)                 # cod-file_zip
_PKG = ("\ueb29", _ORANGE)                # cod-package
_MODEL = ("\ueb29", _TEAL)                # cod-package
_BIN = ("\ueae8", _SLATE)                 # cod-file_binary
_KEY = ("\ueb11", _AMBER)                 # cod-key
_LOCK = ("\uea75", _SLATE)                # cod-lock
_GIT = ("\uea68", _ORANGE)                # cod-source_control
_SERVER = ("\ueb50", _BLUE)               # cod-server
_LAW = ("\ueb12", _SLATE)                 # cod-law

EXT = {
    # Languages
    ".py": _CODE_BLUE, ".pyi": _CODE_BLUE, ".ipynb": _NOTEBOOK,
    ".java": _CODE_ORANGE, ".class": _BIN, ".jar": _PKG, ".war": _PKG,
    ".kt": _CODE_PURPLE, ".kts": _CODE_PURPLE, ".gradle": _CODE_PURPLE,
    ".js": _CODE_AMBER, ".mjs": _CODE_AMBER, ".cjs": _CODE_AMBER, ".jsx": _CODE_AMBER,
    ".ts": _CODE_BLUE, ".tsx": _CODE_BLUE, ".mts": _CODE_BLUE,
    ".go": _CODE_TEAL, ".rs": _CODE_ORANGE,
    ".c": _CODE_BLUE, ".h": _CODE_BLUE, ".cc": _CODE_BLUE, ".cpp": _CODE_BLUE,
    ".cxx": _CODE_BLUE, ".hpp": _CODE_BLUE, ".m": _CODE_BLUE,
    ".rb": _CODE_RED, ".php": _CODE_PURPLE, ".lua": _CODE_BLUE,
    ".swift": _CODE_ORANGE, ".scala": _CODE_RED, ".sc": _CODE_RED, ".cs": _CODE_PURPLE,
    ".vim": _CODE_GREEN, ".bazel": _CODE_GREEN, ".bzl": _CODE_GREEN, ".star": _CODE_GREEN,
    # Web & data
    ".json": _JSON, ".jsonc": _JSON, ".json5": _JSON,
    ".html": _WEB, ".htm": _WEB, ".vue": _CODE_GREEN, ".svelte": _CODE_ORANGE,
    ".css": _STYLE, ".scss": _STYLE, ".sass": _STYLE, ".less": _STYLE,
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
    ".csv": _TABLE, ".tsv": _TABLE, ".xlsx": _TABLE, ".xls": _TABLE, ".ods": _TABLE,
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
    "Dockerfile": _SERVER, "docker-compose.yml": _SERVER, "compose.yaml": _SERVER,
    ".gitignore": _GIT, ".gitattributes": _GIT, ".gitmodules": _GIT,
    "Makefile": _CONF, "CMakeLists.txt": _CONF, "Justfile": _CONF,
    "BUILD": _CODE_GREEN, "WORKSPACE": _CODE_GREEN, ".bazelrc": _CODE_GREEN, ".bazelversion": _CODE_GREEN,
    "pom.xml": _XML, "package.json": _JSON, "LICENSE": _LAW, "LICENSE.md": _LAW,
    "COPYING": _LAW, "mvnw": _TERM,
}


def enabled():
    return os.environ.get("FREX_ICON_STYLE", "rex").lower() != "classic"


def apply(ns):
    """Overlay the Rex outline icon set onto frex/icons.py's module namespace."""
    if not enabled():
        return
    ns["FOLDER"] = FOLDER
    ns["FOLDER_OPEN"] = FOLDER_OPEN
    ns["DEFAULT"] = DEFAULT
    ns["_DOCKER"] = _SERVER
    ns["EXT"].update(EXT)
    ns["NAME"].update(NAME)
