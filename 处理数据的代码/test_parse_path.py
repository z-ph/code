import os
from package.csv_utils import parseRelativePath

# 测试1: 使用默认基准目录 (csv_utils.py所在目录)
default_path = parseRelativePath('../数据/原始数据/附件.xlsx')
print(f"使用默认基准目录的路径: {default_path}")

# 测试2: 传入自定义基准目录 (当前脚本所在目录)
current_dir = os.path.dirname(os.path.abspath(__file__))
custom_path = parseRelativePath('../数据/原始数据/附件.xlsx', current_dir)
print(f"使用自定义基准目录的路径: {custom_path}")

# 测试3: 测试路径规范化
broken_path = parseRelativePath('../../数据//原始数据/../原始数据/附件.xlsx', current_dir)
print(f"规范化后的路径: {broken_path}")

# 验证路径是否正确
def verify_path(path):
    if os.path.exists(path):
        print(f"路径验证成功: {path} 存在")
    else:
        print(f"路径验证失败: {path} 不存在")

verify_path(custom_path)