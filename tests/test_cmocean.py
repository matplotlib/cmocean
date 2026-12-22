'''
Test some basic functions of the colormaps.
'''

import matplotlib
import matplotlib.pyplot as plt
import numpy as np


def test_cmap_import():
    '''Can we import colormaps and make basic plot.

    '''

    from cmocean import cm
    # Loop through all methods in cmocean.
    for name, cmap in vars(cm).items():
        # See if it is a colormap.
        if isinstance(cmap, matplotlib.colors.LinearSegmentedColormap):
            print(name)
            x = np.linspace(0, 10)
            X, _ = np.meshgrid(x, x)
            plt.figure()
            plt.pcolor(X, cmap=cmap)
            plt.title(name)
            plt.close(plt.gcf())


def test_docs_import_plots_explicitly():
    '''Doc plot blocks using cmocean.plots must explicitly import it.'''
    import ast
    import pathlib
    import re
    import subprocess
    import sys
    import textwrap

    docs_dir = pathlib.Path(__file__).resolve().parents[1] / 'docs' / 'source'
    rst_files = sorted(docs_dir.glob('*.rst'))
    assert rst_files

    plot_blocks = []
    block_re = re.compile(
        r'^\.\. plot::[^\n]*\n(?:[ \t]+:[^\n]*\n)*\n((?:[ \t]+[^\n]*\n|\n)+)',
        re.MULTILINE,
    )
    for rst_file in rst_files:
        content = rst_file.read_text(encoding='utf-8') + '\n'
        for match in block_re.finditer(content):
            code = textwrap.dedent(match.group(1)).strip()
            if 'cmocean.plots' in code:
                plot_blocks.append((rst_file.name, code))

    assert plot_blocks

    script = f"""
import ast
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cmocean

assert not hasattr(cmocean, 'plots')

for fname, code in {plot_blocks!r}:
    sys.modules.pop('cmocean.plots', None)
    if hasattr(cmocean, 'plots'):
        delattr(cmocean, 'plots')
    tree = ast.parse(code)
    import_nodes = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    ns = {{}}
    exec(compile(ast.Module(body=import_nodes, type_ignores=[]), fname, 'exec'), ns)
    assert 'cmocean' in ns and hasattr(ns['cmocean'], 'plots'), (
        f"{{fname}} uses cmocean.plots without importing it:\\n{{code}}"
    )

cmocean.plots.quick_plot(cmocean.cm.algae)
plt.close('all')
"""
    result = subprocess.run(
        [sys.executable, '-c', script],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
