"""生成 test/ 目录下的分类测试数据。在 backend 目录执行:

    .\\.venv\\Scripts\\python.exe -m scripts.create_test_data
"""

from pathlib import Path

from docx import Document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEST_ROOT = PROJECT_ROOT / "test"
TEMPLATES = PROJECT_ROOT / "templates"

PAPER_SPEC_PARAS = [
    "试卷总分：100",
    "",
    "【1】满分：50",
    "题目：",
    "简述 TCP 三次握手的过程。",
    "标准答案：",
    "客户端发送 SYN；服务器回复 SYN+ACK；客户端发送 ACK，连接建立。",
    "",
    "【2】满分：50",
    "题目：",
    "什么是死锁？列举四个必要条件。",
    "标准答案：",
    "死锁是多个进程因竞争资源而相互等待；必要条件：互斥、占有且等待、不可抢占、循环等待。",
]


def _write_docx(path: Path, paragraphs: list[str]) -> None:
    doc = Document()
    for text in paragraphs:
        doc.add_paragraph(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def create_paper_spec_template() -> None:
    _write_docx(TEMPLATES / "paper_spec_template.docx", PAPER_SPEC_PARAS)


def create_all() -> None:
    create_paper_spec_template()

    # 教师端：试卷规格 Word（含总分、题干、标准答案）
    _write_docx(
        TEST_ROOT / "paper-spec" / "计算机网络期中_试卷规格.docx",
        PAPER_SPEC_PARAS,
    )

    # 学生答卷：正常完整
    normal = [
        (
            "20210001_张三.docx",
            [
                "【1】",
                "TCP三次握手：客户端发SYN，服务器回复SYN+ACK，客户端发ACK，完成连接建立。",
                "",
                "【2】",
                "死锁是多个进程互相等待对方持有的资源。必要条件包括互斥、占有且等待、不可抢占、循环等待。",
            ],
        ),
        (
            "20210002_李四.docx",
            [
                "【1】",
                "三次握手：SYN → SYN+ACK → ACK。",
                "",
                "【2】",
                "死锁指进程循环等待资源。条件：互斥、占有且等待、不可抢占、循环等待。",
            ],
        ),
    ]
    for name, paras in normal:
        _write_docx(TEST_ROOT / "submissions" / "normal" / name, paras)

    # 高分样例（与标准答案语义接近，便于评阅演示）
    _write_docx(
        TEST_ROOT / "submissions" / "high-score" / "20210001_张三_接近标答.docx",
        [
            "【1】",
            "TCP 三次握手过程：客户端发 SYN；服务器回应 SYN+ACK；客户端再发 ACK，连接建立完成。",
            "",
            "【2】",
            "死锁是若干进程因竞争资源而彼此等待。四个必要条件：互斥、占有且等待、不可抢占、循环等待。",
        ],
    )

    # 低分样例（答偏题/过短）
    _write_docx(
        TEST_ROOT / "submissions" / "low-score" / "20210003_王五_答非所问.docx",
        [
            "【1】",
            "UDP 是无连接协议。",
            "",
            "【2】",
            "进程就是线程。",
        ],
    )

    # 缺题
    _write_docx(
        TEST_ROOT / "submissions" / "partial" / "20210002_李四_缺第2题.docx",
        ["【1】", "三次握手完成连接建立。"],
    )

    # 无效题号
    _write_docx(
        TEST_ROOT / "submissions" / "invalid-question" / "20210003_王五_错题号99.docx",
        ["【99】", "这是一道试卷中不存在的题。"],
    )

    # 非法文件名
    _write_docx(
        TEST_ROOT / "submissions" / "invalid-filename" / "张三.docx",
        ["【1】", "文件名缺少学号，应导入失败。"],
    )

    # 学号不在系统
    _write_docx(
        TEST_ROOT / "submissions" / "invalid-student" / "99999999_不存在.docx",
        ["【1】", "学号不在系统中，应导入失败。"],
    )


def main() -> None:
    create_all()
    print(f"已生成模板: {TEMPLATES / 'paper_spec_template.docx'}")
    print(f"已生成测试数据目录: {TEST_ROOT}")
    for p in sorted(TEST_ROOT.rglob("*.docx")):
        print(f"  - {p.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
