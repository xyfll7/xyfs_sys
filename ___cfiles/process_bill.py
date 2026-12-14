# -*- coding: utf-8 -*-
"""操作发货账单 xlsx：
1. 在 A 列后插入两列（新 B、C 列）
2. 将插入后的 L 列（原 J 列「内部计费重量」）拷贝到 B 列
3. 表头改名：A1=单号、B1=重量、C1=超重金额
另外：原 O 列公式右移到 Q 列后，同步平移公式引用（=M2+N2 -> =O2+P2）。
"""
import re
import shutil
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, column_index_from_string

SRC = Path(__file__).parent / "11月份王红霞发货账单.xlsx"
BACKUP = SRC.with_name(SRC.stem + "_备份.xlsx")

INSERT_AT = 2   # 在第 2 列前插入
INSERT_NUM = 2  # 插入 2 列


def shift_formula(formula: str, insert_at: int, num: int) -> str:
    """将公式中列号 >= insert_at 的单元格引用右移 num 列（跳过绝对列 $ 引用之外的字符串字面量）。"""
    def repl(m):
        dollar, col, row_dollar, row = m.groups()
        idx = column_index_from_string(col)
        if idx >= insert_at:
            col = get_column_letter(idx + num)
        return f"{dollar}{col}{row_dollar}{row}"

    # 去掉字符串字面量后替换单元格引用
    parts = re.split(r'("[^"]*")', formula)
    ref = re.compile(r'(\$?)([A-Z]{1,3})(\$?)(\d+)')
    return "".join(p if p.startswith('"') else ref.sub(repl, p) for p in parts)


def main():
    if not BACKUP.exists():
        shutil.copy2(SRC, BACKUP)
        print(f"已备份原文件 -> {BACKUP.name}")

    wb = openpyxl.load_workbook(SRC)
    ws = wb.worksheets[0]

    # 1. A 列后插入两列
    ws.insert_cols(INSERT_AT, amount=INSERT_NUM)

    # 2. 插入后的 L 列拷贝到 B 列（含表头行，随后 B1 会被改名覆盖）
    for r in range(1, ws.max_row + 1):
        ws.cell(r, 2).value = ws.cell(r, 12).value  # L=12 -> B=2

    # 3. 表头改名
    ws.cell(1, 1).value = "单号"
    ws.cell(1, 2).value = "重量"
    ws.cell(1, 3).value = "超重金额"

    # 修正右移后的公式引用（openpyxl 的 insert_cols 不会自动调整公式）
    fixed = 0
    for row in ws.iter_rows(min_col=INSERT_AT + INSERT_NUM):
        for c in row:
            if c.data_type == "f":
                c.value = shift_formula(c.value, INSERT_AT, INSERT_NUM)
                fixed += 1
    print(f"已平移 {fixed} 个公式的引用")

    wb.save(SRC)
    print(f"已保存 -> {SRC.name}")

    # 验证
    wb2 = openpyxl.load_workbook(SRC)
    ws2 = wb2.worksheets[0]
    print("新表头:", [ws2.cell(1, c).value for c in range(1, 14)])
    print("第2行 A-D:", [ws2.cell(2, c).value for c in range(1, 5)])
    print("B2 == L2:", ws2.cell(2, 2).value == ws2.cell(2, 12).value)
    print("Q2 公式:", ws2.cell(2, 17).value)


if __name__ == "__main__":
    main()