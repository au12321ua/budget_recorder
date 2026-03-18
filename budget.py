#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的记账程序
支持增删改查、按月总结、JSON持久化存储
类Unix指令风格设计
"""

import json
import os
import sys
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional
import calendar

def get_data_dir() -> str:
    """获取数据目录"""
    return os.path.join(os.environ.get('APPDATA', ''), '.budget')

def str_display_width(s: str) -> int:
    """计算字符串的显示宽度，中文字符宽度为2，英文为1"""
    width = 0
    for char in s:
        if '\u4e00' <= char <= '\u9fff':
            width += 2
        else:
            width += 1
    return width

def pad_str(s: str, width: int) -> str:
    """根据显示宽度填充字符串"""
    current_width = str_display_width(s)
    padding = width - current_width
    return s + ' ' * padding

class BudgetManager:
    """记账管理器"""

    def __init__(self, data_file: str = "budget_data.json"):
        """初始化记账管理器

        Args:
            data_file: JSON数据文件路径
        """
        data_path = get_data_dir()
        os.makedirs(data_path, exist_ok=True)
        self.data_file = os.path.join(data_path, data_file)
        self.records = self.load_data()

    def load_data(self) -> List[Dict[str, Any]]:
        """从JSON文件加载数据

        Returns:
            记录列表
        """
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                print(f"警告: 无法读取数据文件 {self.data_file}，创建新文件")
                return []
        return []

    def save_data(self) -> None:
        """保存数据到JSON文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"错误: 无法保存数据到文件 {self.data_file}: {e}")

    def add_record(self, amount: float, category: str, date_str: Optional[str] = None) -> None:
        """添加新记录

        Args:
            amount: 金额（正数为收入，负数为支出）
            category: 类别
            date_str: 日期字符串 (YYYY-MM-DD)，默认为今天
        """
        if date_str is None:
            date = datetime.now().strftime("%Y-%m-%d")
        else:
            # 验证日期格式
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
                date = date_str
            except ValueError:
                print(f"错误: 日期格式不正确，应为 YYYY-MM-DD")
                return

        record = {
            "id": len(self.records) + 1,
            "amount": amount,
            "category": category,
            "date": date
        }

        self.records.append(record)
        self.save_data()
        print(f"添加成功: 记录 #{record['id']} - {date} | {category} | {amount:.2f}")

    def list_records(self, limit: Optional[int] = None, category: Optional[str] = None,
                    month: Optional[str] = None) -> None:
        """列出记录

        Args:
            limit: 限制显示数量
            category: 按类别筛选
            month: 按月份筛选 (YYYY-MM)
        """
        filtered_records = self.records.copy()

        # 按类别筛选
        if category:
            filtered_records = [r for r in filtered_records if r["category"] == category]

        # 按月份筛选
        if month:
            try:
                year, month_num = map(int, month.split('-'))
                filtered_records = [
                    r for r in filtered_records
                    if datetime.strptime(r["date"], "%Y-%m-%d").year == year and
                    datetime.strptime(r["date"], "%Y-%m-%d").month == month_num
                ]
            except ValueError:
                print(f"错误: 月份格式不正确，应为 YYYY-MM")
                return

        # 按日期倒序排序（最新的在前面）
        filtered_records.sort(key=lambda x: x["date"], reverse=True)

        # 限制数量
        if limit and limit > 0:
            filtered_records = filtered_records[:limit]

        if not filtered_records:
            print("没有找到记录")
            return

        # 定义列宽
        col_widths = {'ID': 5, '日期': 12, '类别': 20, '金额': 12, '类型': 8}

        # 打印表头
        header = (
            pad_str('ID', col_widths['ID']) +
            pad_str('日期', col_widths['日期']) +
            pad_str('类别', col_widths['类别']) +
            pad_str('金额', col_widths['金额']) +
            pad_str('类型', col_widths['类型'])
        )
        print(header)
        print("-" * (sum(col_widths.values())))

        total_income = 0
        total_expense = 0

        for record in filtered_records:
            amount = record["amount"]
            record_type = "收入" if amount >= 0 else "支出"

            if amount >= 0:
                total_income += amount
            else:
                total_expense += abs(amount)

            id_str = str(record['id'])
            date_str = record['date']
            category_str = record['category']
            amount_str = f"{amount:.2f}"

            row = (
                pad_str(id_str, col_widths['ID']) +
                pad_str(date_str, col_widths['日期']) +
                pad_str(category_str, col_widths['类别']) +
                pad_str(amount_str, col_widths['金额']) +
                pad_str(record_type, col_widths['类型'])
            )
            print(row)

        print("-" * (sum(col_widths.values())))
        print(f"总收入: {total_income:.2f}")
        print(f"总支出: {total_expense:.2f}")
        print(f"净收入: {total_income - total_expense:.2f}")
        print(f"显示记录数: {len(filtered_records)}")

    def delete_record(self, record_id: int) -> None:
        """删除记录

        Args:
            record_id: 记录ID
        """
        for i, record in enumerate(self.records):
            if record["id"] == record_id:
                deleted_record = self.records.pop(i)
                # 重新分配ID以保持连续性
                for j in range(i, len(self.records)):
                    self.records[j]["id"] = j + 1

                self.save_data()
                print(f"删除成功: 记录 #{record_id} - {deleted_record['date']} | "
                      f"{deleted_record['category']} | {deleted_record['amount']:.2f}")
                return

        print(f"错误: 未找到记录 #{record_id}")

    def update_record(self, record_id: int, amount: Optional[float] = None,
                     category: Optional[str] = None, date_str: Optional[str] = None) -> None:
        """更新记录

        Args:
            record_id: 记录ID
            amount: 新金额
            category: 新类别
            date_str: 新日期 (YYYY-MM-DD)
        """
        for record in self.records:
            if record["id"] == record_id:
                updated = False

                if amount is not None:
                    record["amount"] = amount
                    updated = True

                if category is not None:
                    record["category"] = category
                    updated = True

                if date_str is not None:
                    try:
                        datetime.strptime(date_str, "%Y-%m-%d")
                        record["date"] = date_str
                        updated = True
                    except ValueError:
                        print(f"错误: 日期格式不正确，应为 YYYY-MM-DD")
                        return

                if updated:
                    self.save_data()
                    print(f"更新成功: 记录 #{record_id}")
                    print(f"  日期: {record['date']}")
                    print(f"  类别: {record['category']}")
                    print(f"  金额: {record['amount']:.2f}")
                else:
                    print("警告: 没有提供更新字段")
                return

        print(f"错误: 未找到记录 #{record_id}")

    def monthly_summary(self, month: str, detailed: bool = False) -> None:
        """按月总结

        Args:
            month: 月份 (YYYY-MM)
            detailed: 是否显示详细版（按类别）
        """
        try:
            year, month_num = map(int, month.split('-'))
        except ValueError:
            print(f"错误: 月份格式不正确，应为 YYYY-MM")
            return

        # 获取该月的记录
        month_records = [
            r for r in self.records
            if datetime.strptime(r["date"], "%Y-%m-%d").year == year and
            datetime.strptime(r["date"], "%Y-%m-%d").month == month_num
        ]

        if not month_records:
            print(f"{month} 没有记录")
            return

        total_income = 0
        total_expense = 0

        if detailed:

            # 详细版：按类别统计
            category_stats = {}

            for record in month_records:
                amount = record["amount"]
                category = record["category"]

                if category not in category_stats:
                    category_stats[category] = {"income": 0, "expense": 0}

                if amount >= 0:
                    category_stats[category]["income"] += amount
                    total_income += amount
                else:
                    category_stats[category]["expense"] += abs(amount)
                    total_expense += abs(amount)

            # 获取月份名称
            month_name = calendar.month_name[month_num]

            print(f"{year}年{month_num}月 ({month_name}) 详细总结")


            # 定义列宽
            col_widths = {'类别': 20, '收入': 12, '支出': 12, '净额': 12}

            # 打印表头
            header = (
                pad_str('类别', col_widths['类别']) +
                pad_str('收入', col_widths['收入']) +
                pad_str('支出', col_widths['支出']) +
                pad_str('净额', col_widths['净额'])
            )

            print("=" * (sum(col_widths.values())))
            print(header)
            print("-" * (sum(col_widths.values())))

            for category, stats in sorted(category_stats.items()):
                net = stats["income"] - stats["expense"]
                row = (
                    pad_str(category, col_widths['类别']) +
                    pad_str(str(stats['income']), col_widths['收入']) +
                    pad_str(str(stats['expense']), col_widths['支出']) +
                    pad_str(str(net), col_widths['净额'])
                )
                print(row)

            print("-" * (sum(col_widths.values())))

        else:
            # 简洁版：只显示总收入支出
            for record in month_records:
                amount = record["amount"]
                if amount >= 0:
                    total_income += amount
                else:
                    total_expense += abs(amount)

            # 获取月份名称
            month_name = calendar.month_name[month_num]

            print(f"{year}年{month_num}月 ({month_name}) 简洁总结")
            print("=" * 30)
            print(f"总收入:  {total_income:>10.2f}")
            print(f"总支出:  {total_expense:>10.2f}")
            print(f"净收入:  {(total_income - total_expense):>10.2f}")
            print("=" * 30)

        print(f"记录数量: {len(month_records)}")

    def search_records(self, keyword: str) -> None:
        """搜索记录（按类别关键词）

        Args:
            keyword: 搜索关键词
        """
        filtered_records = [
            r for r in self.records
            if keyword.lower() in r["category"].lower()
        ]

        if not filtered_records:
            print(f"没有找到包含 '{keyword}' 的记录")
            return

        print(f"搜索 '{keyword}' 的结果:")
        self.list_records(category=keyword)

    def clear_all(self) -> None:
        """清除所有记录"""
        confirm = input("确定要清除所有记录吗？(y/N): ")
        if confirm.lower() == 'y':
            self.records = []
            self.save_data()
            print("所有记录已清除")
        else:
            print("操作已取消")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="简单的记账程序",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  budget add 100.0 "工资"                         # 添加收入记录
  budget add -50.5 "餐饮" --date|-d 2024-01-15    # 添加支出记录
  budget list                                     # 列出所有记录
  budget list --limit|-l 10                       # 列出最近10条记录
  budget list --category|-c "餐饮"                # 列出餐饮类记录
  budget delete 5                                 # 删除ID为5的记录
  budget update 3 --amount|-a 120.0               # 更新ID为3的金额
  budget summary 2024-01                          # 2024年1月简洁总结
  budget summary 2024-01 --detailed               # 2024年1月详细总结
  budget search "餐饮"                            # 搜索餐饮相关记录
  budget clear                                    # 清除所有记录
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='命令')

    # add 命令
    add_parser = subparsers.add_parser('add', help='添加新记录')
    add_parser.add_argument('amount', type=float, help='金额（正数为收入，负数为支出）')
    add_parser.add_argument('category', help='类别')
    add_parser.add_argument('--date', '-d', help='日期 (YYYY-MM-DD)，默认为今天')

    # list 命令
    list_parser = subparsers.add_parser('list', help='列出记录')
    list_parser.add_argument('--limit', '-l', type=int, help='限制显示数量')
    list_parser.add_argument('--category', '-c', help='按类别筛选')
    list_parser.add_argument('--month', '-m', help='按月份筛选 (YYYY-MM)')

    # delete 命令
    delete_parser = subparsers.add_parser('delete', help='删除记录')
    delete_parser.add_argument('record_id', type=int, help='记录ID')

    # update 命令
    update_parser = subparsers.add_parser('update', help='更新记录')
    update_parser.add_argument('record_id', type=int, help='记录ID')
    update_parser.add_argument('--amount', '-a', type=float, help='新金额')
    update_parser.add_argument('--category', '-c', help='新类别')
    update_parser.add_argument('--date', '-d', help='新日期 (YYYY-MM-DD)')

    # summary 命令
    summary_parser = subparsers.add_parser('summary', help='按月总结')
    summary_parser.add_argument('month', help='月份 (YYYY-MM)')
    summary_parser.add_argument('--detailed', action='store_true', help='显示详细版（按类别）')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索记录')
    search_parser.add_argument('keyword', help='搜索关键词')

    # clear 命令
    clear_parser = subparsers.add_parser('clear', help='清除所有记录')

    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()

    # 创建记账管理器
    manager = BudgetManager()

    # 执行命令
    if args.command == 'add':
        manager.add_record(args.amount, args.category, args.date)

    elif args.command == 'list':
        manager.list_records(args.limit, args.category, args.month)

    elif args.command == 'delete':
        manager.delete_record(args.record_id)

    elif args.command == 'update':
        manager.update_record(args.record_id, args.amount, args.category, args.date)

    elif args.command == 'summary':
        manager.monthly_summary(args.month, args.detailed)

    elif args.command == 'search':
        manager.search_records(args.keyword)

    elif args.command == 'clear':
        manager.clear_all()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()