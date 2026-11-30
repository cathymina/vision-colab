"""Prepare a private, page-aware index directly from a lecture ZIP."""
import argparse
import gzip
import json
import tempfile
from pathlib import Path
from zipfile import ZipFile

import pymupdf
from colab import chunks


def prepare(archive, output, ocr):
    rows, reports, warnings = [], [], []
    with ZipFile(archive) as course:
        for name in sorted(course.namelist()):
            if not name.lower().endswith('.pdf') or '__MACOSX/' in name:
                continue
            with pymupdf.open(stream=course.read(name), filetype='pdf') as doc:
                counts = dict(file=name, pages=len(doc), native=0, ocr=0, empty=0)
                for n, page in enumerate(doc, 1):
                    text = page.get_text(sort=True).strip()
                    used_ocr = False
                    if ocr and not text:
                        tp = page.get_textpage_ocr(language='eng', dpi=150, full=True)
                        text = page.get_text(textpage=tp, sort=True).strip()
                        used_ocr = bool(text)
                    counts['ocr' if used_ocr else 'native' if text else 'empty'] += 1
                    rows.extend(dict(file=name,page=n,text=t,ocr=used_ocr) for t in chunks(text))
                reports.append(counts)
                if counts['empty']:
                    warnings.append(f"{name}: {counts['empty']} pages without searchable text.")
    if not rows:
        raise ValueError('No searchable PDF pages in the archive.')
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output) as tmp:
        with gzip.open(tmp.name, 'wt', encoding='utf-8') as fp:
            json.dump(dict(chunks=rows,coverage=reports,warnings=warnings),fp,ensure_ascii=False)
        # Copy atomically while preserving the temporary file's context cleanup.
        import os
        stage = Path(tmp.name + '.ready')
        os.link(tmp.name, stage)
        os.replace(stage, output / 'course-index.json.gz')
    print(len(reports),'PDFs;',len(rows),'passages')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--ocr-empty', action='store_true')
    args=parser.parse_args()
    prepare(args.archive,args.output,args.ocr_empty)
