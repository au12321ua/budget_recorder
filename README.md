# 简单记账程序

一个运行于Windows环境的简单的命令行记账程序，支持增删改查、按月总结、JSON持久化存储，采用类Unix指令风格设计。

## 功能特性

1. **JSON文件持久化存储** - 数据保存在 `%APPDATA%/.budget/budget_data.json` 文件中
2. **账单属性** - 金额、类别、日期
3. **基本操作** - 增删改查
4. **按月总结** - 支持详细版（按类别）和简洁版（总收入支出）
5. **类Unix指令风格** - 命令行参数设计
6. **Windows可执行文件** - 支持打包为exe

## 安装与使用

### 直接使用Python脚本

```bash
# 查看帮助
python budget.py --help

# 添加收入记录
python budget.py add 100.0 "工资"

# 添加支出记录
python budget.py add -50.5 "餐饮" --date 2024-01-15

# 列出所有记录
python budget.py list

# 列出最近10条记录
python budget.py list --limit 10

# 按类别列出记录
python budget.py list --category "餐饮"

# 按月份列出记录
python budget.py list --month 2024-01

# 删除记录
python budget.py delete 5

# 更新记录
python budget.py update 3 --amount 120.0
python budget.py update 3 --category "交通"
python budget.py update 3 --date 2024-01-20

# 按月总结（简洁版）
python budget.py summary 2024-01

# 按月总结（详细版）
python budget.py summary 2024-01 --detailed

# 搜索记录
python budget.py search "餐饮"

# 清除所有记录
python budget.py clear
```

### 打包为Windows可执行文件

```bash
# 使用提供的打包脚本
python build_exe.py
```

打包后的exe文件在 `dist/` 目录下。

## 数据格式

数据保存在 `%APPDATA%/.budget/budget_data.json` 文件中，格式如下：

```json
[
  {
    "id": 1,
    "amount": 100.0,
    "category": "工资",
    "date": "2024-01-15"
  },
  {
    "id": 2,
    "amount": -50.5,
    "category": "餐饮",
    "date": "2024-01-15"
  }
]
```

- **amount**: 正数表示收入，负数表示支出
- **category**: 类别名称
- **date**: 日期，格式为 YYYY-MM-DD

## 项目结构

```
budget/
├── budget.py          # 主程序
├── requirements.txt   # 依赖说明
├── README.md         # 说明文档
└── build_exe.py      # 打包脚本
```

## 注意事项

1. 程序会自动创建 `budget_data.json` 文件保存数据
2. 日期格式必须为 `YYYY-MM-DD`
3. 金额正数表示收入，负数表示支出
4. 清除所有记录需要确认操作

## 许可证

MIT License