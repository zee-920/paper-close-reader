# 工作台数据与构建

使用 UTF-8 JSON，建成后的 `reader.html` 与 JSON 一起保留，方便增补或更正。`pdf` 中的相对路径以 HTML 所在目录为基准。源论文可继续使用原来的目录，生成前先确认输出位置与相对链接匹配。

```json
{
  "title": "双栏文献精读",
  "papers": [
    {
      "id": "example-paper",
      "title": "Example title",
      "version": "作者存档 v2",
      "source": "https://example.org/paper",
      "pdf": "papers/example.pdf",
      "page_count": 12,
      "coverage": "核对了方法和主要实验",
      "cards": [
        {
          "category": "方法",
          "title": "模型如何处理缺失观测",
          "locator": "§3.2 · 图 2",
          "page": 4,
          "reading_label": "重点意译",
          "reading": "用中文解释对应段落，保留重要条件、术语和指标。",
          "annotation": "说明可迁移点，或指出需要独立验证的假设。"
        }
      ]
    }
  ]
}
```

- 文档至少有一个论文条目。论文的 `id`、`title`、`coverage` 和 `cards` 必填。`id` 在整个工作台唯一，小写字母开头，可用数字和短横线，更新时保持稳定。
- `source` 是已核对的 HTTPS 原文入口，可省略。`pdf` 是已核对的 HTTPS PDF 或位于输出目录内的本地相对地址，可省略。两者都没有时，左栏明确显示原文未附上。原文只有 HTML 时填 `source`。
- `page_count` 可省略。有 `page` 跳转的卡片需要 `pdf` 和已核对的 `page_count`。页码用 PDF 查看器从 1 开始的计数。无 PDF 或页码未知时省略 `page`，保留可查的 `locator`。
- `cards` 可为空，适合全文暂不可得时保留阅读入口。每张卡片需提供 `category`、`title`、`locator`、`reading_label` 和 `reading`。`reading_label` 可用「节选翻译」「重点意译」或「摘要意译」。可选 `excerpt` 仅用于可引用的简短原文，`annotation` 用于补充分析。

```text
python /path/to/paper-close-reader/scripts/build_reader.py notes.json --output reader.html
```

生成后检查一个本地有页码条目和一个仅在线条目，核对中文、数字单位和来源链接。用浏览器打开 HTML。如果浏览器阻止嵌入 PDF，可以点击「独立打开」，显示已选页码的原文地址。每篇论文的个人批注保存在当前浏览器和工作台地址对应的本地存储中。移动工作台时一并移动本地 PDF 文件夹。
