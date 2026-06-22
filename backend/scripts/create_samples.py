"""生成官方模板与测试样例 docx。在项目根目录执行: python -m scripts.create_samples"""

from pathlib import Path

from docx import Document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = PROJECT_ROOT / "templates"
SAMPLES = PROJECT_ROOT / "samples"


def _write_docx(path: Path, paragraphs: list[str]) -> None:
    doc = Document()
    for text in paragraphs:
        doc.add_paragraph(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def create_template() -> None:
    _write_docx(
        TEMPLATES / "answer_template.docx",
        [
            "【1】",
            "请在此填写第一题答案。",
            "",
            "【2】",
            "请在此填写第二题答案。",
        ],
    )


def create_samples() -> None:
    _write_docx(
        SAMPLES / "20210001_张三.docx",
        [
            "【1】",
            "TCP三次握手：客户端发SYN，服务器回复SYN+ACK，客户端发ACK。",
            "",
            "【2】",
            "死锁是多个进程互相等待资源。必要条件：互斥、占有且等待、不可抢占、循环等待。",
        ],
    )
    _write_docx(
        SAMPLES / "20210002_李四_缺第2题.docx",
        [
            "【1】",
            "三次握手完成连接建立。",
        ],
    )
    _write_docx(
        SAMPLES / "20210003_王五_错题号99.docx",
        [
            "【99】",
            "这是一道不存在的题。",
        ],
    )
    _write_docx(
        SAMPLES / "99999999_不存在.docx",
        ["【1】", "学号不在系统中。"],
    )
    _write_docx(
        SAMPLES / "张三.docx",
        ["【1】", "非法文件名。"],
    )


def main() -> None:
    create_template()
    create_samples()
    print(f"已生成模板: {TEMPLATES / 'answer_template.docx'}")
    print(f"已生成样例: {SAMPLES}")


if __name__ == "__main__":
    main()
