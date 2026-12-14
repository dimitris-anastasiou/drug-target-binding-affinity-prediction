"""Execute each analysis notebook without overwriting the source files."""

from pathlib import Path

import nbformat
from nbclient import NotebookClient


def main() -> None:
    """
    Run all notebooks in isolated kernels and fail on missing files or cell errors.
    """
    # Resolve notebooks relative to this script even when invoked outside the checkout.
    directory = Path(__file__).resolve().parent
    notebooks = sorted(directory.glob('*.ipynb'))
    if not notebooks:
        raise FileNotFoundError('No notebooks found')

    # Use the same working directory as an interactive notebook session.
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(notebook, timeout=120, kernel_name='python3').execute(cwd=str(directory))
        print(f'Passed {path.name}')


if __name__ == '__main__':
    main()
