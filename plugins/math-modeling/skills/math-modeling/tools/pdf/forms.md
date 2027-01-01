# PDF 表单

以下命令从项目目录执行，`$S` 指向本工具的 `scripts` 目录。填写已知信息，另存副本。页码从 1 开始。

## 可编辑字段

用 `python "$S/check_fillable_fields.py" 原件.pdf` 查看是否有表单字段。有字段时用 pypdf 工具提取编号与选项。

```sh
python "$S/extract_form_field_info.py" 原件.pdf 字段.json
python "$S/fill_fillable_fields.py" 原件.pdf 填值.json 输出.pdf
```

`填值.json` 是数组，例如 `[{"field_id":"team","page":1,"value":"0123"}]`。编号和页码取自提取结果。复选框用 `checked_value` 或 `unchecked_value`，单选和下拉框用对应选项的 `value`。

## 印刷表格或扫描页

`python "$S/extract_form_structure.py" 原件.pdf 结构.json` 用 pdfplumber 定位标签与横线。扫描页可用 `convert_pdf_to_images.py 原件.pdf 已有输出目录` 辅助定位，脚本会缩放图片。用整页左上角为原点，框为 `[左, 上, 右, 下]`。建议统一用 PDF 点，图片像素分别按页面与图片的宽高比折算。将结构中的 `width`、`height` 对应到下例中的 `pdf_width`、`pdf_height`。

```json
{
  "pages": [{"page_number":1,"pdf_width":595,"pdf_height":842}],
  "form_fields": [{
    "page_number":1, "description":"队号",
    "label_bounding_box":[40,60,80,80],
    "entry_bounding_box":[85,60,165,80],
    "entry_text":{"text":"0123","font_size":12}
  }]
}
```

```sh
python "$S/check_bounding_boxes.py" 定位.json
python "$S/fill_pdf_form_with_annotations.py" 原件.pdf 定位.json 输出.pdf
```

坐标检查要看输出中的 `FAILURE`，仅凭退出码会漏报。写入的是 FreeText 批注，交付前确认接收方允许批注，预览或打印时核对位置、可见性和字形。
