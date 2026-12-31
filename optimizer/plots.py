"""Build file-only plots without loading a desktop GUI or changing its backend."""
import os
from pathlib import Path
import tempfile


def plot_figure(figsize, output_path):
    if not output_path:
        import matplotlib.pyplot as plt

        return plt.figure(figsize=figsize)
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=figsize)
    FigureCanvasAgg(figure)
    return figure


def finish_plot(figure, output_path, *, dpi=160, tight=True):
    if not output_path:
        import matplotlib.pyplot as plt

        try:
            plt.show()
        finally:
            plt.close(figure)
        return

    # An interrupted render should not replace the last complete image.
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.suffix:
        path = path.with_suffix(".png")
    fd, temp_name = tempfile.mkstemp(prefix=".plot-", suffix=path.suffix, dir=path.parent)
    try:
        os.close(fd)
        figure.savefig(temp_name, dpi=dpi, bbox_inches="tight" if tight else None)
        os.replace(temp_name, path)
    finally:
        Path(temp_name).unlink(missing_ok=True)
        figure.clear()
