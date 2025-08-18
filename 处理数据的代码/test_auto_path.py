import os
from package.csv_utils import parseRelativePath


def test_function_call():
    """测试在函数中调用parseRelativePath"""
    # 相对于调用方模块的路径
    relative_path = '../数据/原始数据/附件.xlsx'
    
    # 调用parseRelativePath，不提供base_dir参数
    absolute_path = parseRelativePath(relative_path)
    
    print("=== 函数内部调用测试 ===")
    print(f"相对路径: {relative_path}")
    print(f"解析后的绝对路径: {absolute_path}")
    print(f"路径是否存在: {os.path.exists(absolute_path)}")
    print()


if __name__ == '__main__':
    """主程序测试"""
    # 相对于调用方模块的路径
    relative_path = '../数据/原始数据/附件.xlsx'
    
    # 调用parseRelativePath，不提供base_dir参数
    absolute_path = parseRelativePath(relative_path)
    
    print("=== 主程序直接调用测试 ===")
    print(f"相对路径: {relative_path}")
    print(f"解析后的绝对路径: {absolute_path}")
    print(f"路径是否存在: {os.path.exists(absolute_path)}")
    print()
    
    # 调用函数测试
    test_function_call()
    
    # 测试提供base_dir参数的情况
    custom_base_dir = os.path.dirname(os.path.abspath(__file__))
    absolute_path_custom = parseRelativePath('../数据/原始数据/附件.xlsx', custom_base_dir)
    
    print("=== 提供自定义base_dir测试 ===")
    print(f"自定义base_dir: {custom_base_dir}")
    print(f"相对路径: {relative_path}")
    print(f"解析后的绝对路径: {absolute_path_custom}")
    print(f"路径是否存在: {os.path.exists(absolute_path_custom)}")