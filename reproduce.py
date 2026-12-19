"""Execute the portfolio notebook and verify its outputs on a fresh kernel."""
import json
import os
import sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from pandas import read_csv
from pandas.testing import assert_frame_equal

ROOT = Path(__file__).resolve().parent

def main():
    os.chdir(ROOT)
    build = ROOT / 'build'
    build.mkdir(exist_ok=True)
    os.environ['MPLBACKEND'] = 'module://matplotlib_inline.backend_inline'
    os.environ['MPLCONFIGDIR'] = str(build / 'mpl')
    os.environ['IPYTHONDIR'] = str(build / 'ipython')
    book = nbformat.read('analysis.ipynb', 4)
    nbformat.validate(book)
    km = KernelManager(kernel_name='python3')
    km.kernel_spec.argv[0] = sys.executable
    client = NotebookClient(book, km=km, timeout=300, record_timing=False)
    print('Running analysis.ipynb with', sys.executable, flush=True)
    client.execute(cleanup_kc=True)
    nbformat.validate(book)
    charts = sum('image/png' in o.get('data',{}) for c in book.cells for o in c.get('outputs',[]))
    if charts != 4:
        raise ValueError(f'Expected four charts, got {charts}')
    nbformat.write(book, build / 'analysis.ipynb')
    out = build / 'tableau_export'
    expected = ROOT / 'tableau_export'
    files = sorted(expected.glob('*.csv'))
    if len(files) != 10:
        raise ValueError('Missing or unexpected reference CSVs')
    for f in files:
        assert_frame_equal(read_csv(f), read_csv(out / f.name), rtol=1e-10, atol=1e-12)
    geo = 'district_map.geojson'
    if json.loads((expected / geo).read_bytes()) != json.loads((out / geo).read_bytes()):
        raise ValueError('District geometry or attributes differ')
    print('Verified four charts, ten CSV tables and the 59-district map.', flush=True)
    from scripts.tableau import verify
    verify(out, build / 'series', ROOT / 'NYC_Rat_Inspection_Analytics.twbx')

if __name__ == '__main__':
    main()
