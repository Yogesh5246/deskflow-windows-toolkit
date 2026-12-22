# DeskFlow

A small Windows desktop toolkit for repetitive everyday tasks. DeskFlow brings a few useful utilities into one focused interface: batch file renaming, a color picker, and a lightweight clipboard history.

The project is intentionally local-first. It does not require an account, send files anywhere, or collect analytics.

## Features

- **Batch rename** — preview filename changes before applying them; supports find/replace, prefix, suffix, and numbered sequences.
- **Color picker** — choose a color and copy its HEX or RGB value.
- **Clipboard history** — keep a short in-memory list of recently copied text while the app is open.
- **Keyboard-friendly UI** — clear labels, predictable controls, and a compact layout.

## Requirements

- Windows 10 or 11
- Python 3.10 or newer

## Run from source

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## Batch rename notes

DeskFlow only renames files in the folder you select. It previews the full result first and skips a rename if the destination already exists. It does not delete file contents.

## Project layout

```text
deskflow-windows-toolkit/
├── deskflow/
│   ├── tools/
│   │   ├── clipboard.py
│   │   └── rename.py
│   └── window.py
├── tests/
│   └── test_rename.py
├── main.py
├── requirements.txt
└── pyproject.toml
```

## Development

Run the tests with:

```powershell
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
