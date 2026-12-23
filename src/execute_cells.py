"""Run a notebook in a dedicated IPython process without a listening Jupyter server."""
from pathlib import Path
import sys

import nbformat as nb
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
import plotly.io as pio


def run(path):
    sys.path.insert(0, str(Path.cwd()))
    shell = InteractiveShell.instance()
    pio.renderers.default = 'plotly_mimetype'
    book = nb.read(path, as_version=4)
    count = 0
    for i, cell in enumerate(book.cells):
        if cell.cell_type != 'code':
            continue
        count += 1
        print('Cell', i, flush=True)
        with capture_output() as out:
            result = shell.run_cell(cell.source, store_history=True)
        result.raise_error()
        cell.execution_count = count
        cell.outputs = []
        for name, text in [('stdout', out.stdout), ('stderr', out.stderr)]:
            if text:
                cell.outputs.append(nb.v4.new_output('stream', name=name, text=text))
        for obj in out.outputs:
            cell.outputs.append(nb.v4.new_output('display_data', data=obj.data, metadata=obj.metadata or {}))
    nb.validate(book)
    nb.write(book, path)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
