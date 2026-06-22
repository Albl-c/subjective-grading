"""命令行解析工具: python -m scripts.parse_docx ..\\samples\\20210001_张三.docx"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.nlp.docx_parser import parse_answer_docx
from app.nlp.filename_parser import parse_filename
from app.nlp.import_validator import validate_answers


def main() -> None:
    parser = argparse.ArgumentParser(description="解析答卷 docx")
    parser.add_argument("path", type=Path)
    parser.add_argument(
        "--question-map",
        default="1:1,2:2",
        help="题号:question_id，如 1:1,2:2",
    )
    args = parser.parse_args()

    info = parse_filename(args.path.name)
    docx_result = parse_answer_docx(args.path)

    qmap = {}
    for pair in args.question_map.split(","):
        no, qid = pair.split(":")
        qmap[no.strip()] = int(qid.strip())

    validation = validate_answers(docx_result.answers, qmap, set(qmap.keys()))

    out = {
        "filename": info.original_filename,
        "student_no": info.student_no,
        "student_name": info.student_name,
        "warnings": docx_result.warnings + validation.warnings,
        "items": [
            {
                "question_no": i.question_no,
                "status": i.status,
                "preview": i.answer_text[:80],
            }
            for i in validation.items
        ],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
