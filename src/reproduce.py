"""Execute the study in a separate workspace. Never modify the team release."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.request import urlretrieve

import nbformat
import pandas as pd
from rebuild_local import BASE, SOURCES

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def prepare(work, raw):
    work.mkdir(parents=True, exist_ok=False)
    for folder in ('src', 'geography', 'images', 'notebooks', 'dashboard', '.streamlit'):
        shutil.copytree(ROOT / folder, work / folder, ignore=shutil.ignore_patterns('__pycache__', '.ipynb_checkpoints', 'secrets.toml'))
    for name in ('requirements.txt', 'README.md'):
        shutil.copy2(ROOT / name, work)
    for key, expected in SOURCES.items():
        path = work / 'data' / ('raw' if key.endswith('parquet') else 'reference') / Path(key).name
        path.parent.mkdir(parents=True, exist_ok=True)
        if raw:
            shutil.copyfile(raw / path.name, path)
        else:
            urlretrieve(BASE + key, path)
        if digest(path) != expected:
            raise ValueError(f'Input version mismatch: {path.name}')
    print('Four source hashes verified', flush=True)


def execute(work, number):
    """Parameterize copies only. Keep the original Drive checks intact in Git."""
    path = next((work / 'notebooks').glob(f'{number:02}_*.ipynb'))
    nb = nbformat.read(path, as_version=4)
    settings = {'SAVE_TO_GOOGLE_DRIVE', 'AUTO_DOWNLOAD_REPORT', 'AUTO_DOWNLOAD_REVIEW_ZIP'}
    if number in (4, 5, 6):
        manifest = json.loads((work / 'report/tables/03_processing_manifest_CANDIDATE.json').read_text(encoding='utf8'))
        if set(manifest['source_sha256'].values()) != {v for k,v in SOURCES.items() if k.endswith('parquet')}:
            raise ValueError('Unexpected notebook 03 source')
    for cell in nb.cells:
        if cell.cell_type != 'code':
            continue
        s = cell.source
        if s.startswith('%pip'):
            s = '# Dependencies installed through requirements.txt'
        for name in settings:
            s = s.replace(name + ' = True', name + ' = False')
        if number == 1:
            s = s.replace('input_files = {}', "SOURCES.pop('data_dictionary_trip_records_yellow.pdf', None)\ninput_files = {}")
        if number == 6:
            start = s.find("try:\n    pdf_path = download_reference(")
            if start >= 0:
                end = s.index("reference_manifest = {", start)
                s = (s[:start] + "reference_status[optional_name] = {'status':'See official dictionary link in README'}\n" + s[end:])
        if number in (4, 5, 6) and 'EXPECTED = {' in s:
            s += '\n# Verify against the fresh notebook 03 audit, independent of Parquet encoding.\n'
            s += f"for month, fingerprint in {manifest['processed_candidate_sha256']!r}.items():\n    EXPECTED[month]['sha256'] = fingerprint\n"
        cell.source = s
    print('Executing', path.name, flush=True)
    nbformat.write(nb, path)
    subprocess.run([sys.executable, str(ROOT / "src/execute_cells.py"), str(path)], cwd=work, check=True)


def release(work):
    drive = work / 'local_release'
    (drive / 'review_outputs').mkdir(parents=True)
    shutil.copyfile(work / 'idav_03_full_data_review_outputs.zip', drive / 'review_outputs/idav_03_full_data_review_outputs.zip')
    shutil.copytree(work / 'data/processed', drive / 'candidates')
    shutil.copytree(work / 'data/reference', drive / 'shared_data/v1/reference')
    os.environ['IDAV_DRIVE_ROOT'] = str(drive)
    execute(work, 6)
    shutil.move(drive / 'shared_data/v1', work / 'data/v1')


def compare(work):
    names = []
    for path in sorted((ROOT / 'report/tables').glob('*.csv')):
        original = pd.read_csv(path)
        current = pd.read_csv(work / 'report/tables' / path.name)
        pd.testing.assert_frame_equal(original, current, check_dtype=False, check_exact=False,
                                      rtol=0, atol=1e-8, obj=path.name)
        names.append(path.name)
    print('Verified', len(names), 'tables', flush=True)


def run(work, raw=None):
    if len(list((ROOT / 'report/tables').glob('*.csv'))) != 32:
        raise ValueError('Expected all 32 reference tables in report/tables.')
    if not __debug__:
        raise RuntimeError('Run without -O so notebook and script checks remain active.')
    prepare(work, raw)
    for n in range(1, 6):
        execute(work, n)
    release(work)
    for n in (7, 8):
        execute(work, n)
    for script in ('geography/study.py', 'src/robustness.py', 'src/zone_sensitivity.py',
                   'src/story_figure.py', 'src/matched_routes.py'):
        subprocess.run([sys.executable, script], cwd=work, check=True)
    # Regenerate the six detailed geographic tables alongside the 26 integrated study tables.
    subprocess.run([sys.executable, '-m', 'geography.project_analysis'], cwd=work, check=True)
    compare(work)
    execute(work, 9)
    print('Complete:', work)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'data/reproduction')
    parser.add_argument('--raw-dir', type=Path, help='Folder with the four original TLC files')
    args = parser.parse_args()
    run(args.out.resolve(), args.raw_dir)
