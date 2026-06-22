# 测试数据说明

本目录存放**按场景分类**的 Word 测试文件。

## 目录结构

| 目录 | 用途 | 预期结果 |
|------|------|----------|
| `paper-spec/` | 教师试卷规格 Word（总分+题干+标答） | 创建试卷评阅时上传解析 |
| `submissions/normal/` | 正常完整学生答卷 | 导入成功，评阅可得合理分数 |
| `submissions/high-score/` | 与标答语义接近 | 导入成功，评阅得分偏高 |
| `submissions/low-score/` | 答非所问/过短 | 导入成功，评阅得分偏低 |
| `submissions/partial/` | 缺少部分题目 | 导入成功，缺题得 0 分 |
| `submissions/invalid-question/` | 含试卷外题号 | 导入成功，无效题号 warning |
| `submissions/invalid-filename/` | 文件名不合规 | **导入失败** |
| `submissions/invalid-student/` | 学号不在系统 | **导入失败** |

## 重新生成

```powershell
cd subjective-grading\backend
.\.venv\Scripts\python.exe -m scripts.create_test_data
```

同时生成 `templates/paper_spec_template.docx`（创建页可下载）。

## 使用前提

- 种子学生学号：`20210001`、`20210002`、`20210003`
- 学生答卷格式：`【题号】` + 答案（见 `docs/answer-body-spec.md`）
- 试卷规格格式：见 `docs/paper-spec-docx-spec.md`

## 推荐试用顺序

1. **创建试卷评阅**：上传 `paper-spec/计算机网络期中_试卷规格.docx`
2. **批量导入**：`submissions/normal/` 下全部文件
3. **自动评阅** → 查看成绩
