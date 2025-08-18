import pandas as pd
import os
import sys
import importlib.util



# 获取当前脚本的绝对路径
script_dir = os.path.dirname(os.path.abspath(__file__))

# 定义csv_utils.py的绝对路径
data_code_dir = os.path.abspath(os.path.join(script_dir, '../../处理数据的代码'))
package_dir = os.path.join(data_code_dir, 'package')
csv_utils_path = os.path.join(package_dir, 'csv_utils.py')

# 检查文件是否存在
if not os.path.exists(csv_utils_path):
    raise FileNotFoundError(f"找不到csv_utils.py文件: {csv_utils_path}")

# 动态导入csv_utils.py
spec = importlib.util.spec_from_file_location('csv_utils', csv_utils_path)
csv_utils = importlib.util.module_from_spec(spec)
sys.modules['csv_utils'] = csv_utils
spec.loader.exec_module(csv_utils)

# 重命名函数以保持代码一致性
parseRelativePath = csv_utils.parseRelativePath
save_df_to_csv = csv_utils.save_df_to_csv


def calculate_grouped_means(df, type_column, diff_column, component_columns):
    """
    按玻璃类型和分化状态分组，计算化学成分的均值
    
    参数:
        df (pd.DataFrame): 包含玻璃类型、分化状态和CLR变换后化学成分的数据框
        type_column (str): 玻璃类型列名
        diff_column (str): 分化状态列名
        component_columns (list): 化学成分列名列表
    
    返回:
        pd.DataFrame: 按玻璃类型和分化状态分组的均值数据
    """
    # 按玻璃类型和分化状态分组，计算均值
    grouped = df.groupby([type_column, diff_column])[component_columns].mean()
    return grouped


def calculate_mean_ratio_by_type_and_diff(df):
    """
    基于分组均值，计算未分化/分化样本的成分均值比
    
    参数:
        df (pd.DataFrame): 包含玻璃类型、分化状态和CLR变换后化学成分的数据框
    
    返回:
        pd.DataFrame: 每个玻璃类型、每个化学成分的均值比
    """
        # 定义列名
    type_column = '类型'  # 玻璃类型列名
    diff_column = '表面风化'  # 使用'表面风化'作为分化状态列
    # 根据文物采样点的备注信息，修改表面风化状态
    # 假设文物采样点的备注信息在'文物采样点'列中
    table2_clr = df
    if '文物采样点' in table2_clr.columns:
        # 将备注中包含'未风化点'的样本标记为'无风化'
        table2_clr.loc[table2_clr['文物采样点'].str.contains('未风化点', na=False), diff_column] = '无风化'
        print("已根据文物采样点备注信息更新表面风化状态")
    else:
        print("警告: 数据中未找到'文物采样点'列，无法根据备注信息更新表面风化状态")

    # 检查分化状态列是否存在
    if diff_column not in table2_clr.columns:
        raise ValueError(f"数据中缺少分化状态列: {diff_column}")
    
    # 检查分化状态值的有效性
    diff_values = table2_clr[diff_column].unique()
    print(f"分化状态值: {diff_values}")
    
    # 自动识别化学成分列（假设化学成分列名包含'('）
    component_columns = [col for col in table2_clr.columns if '(' in col]
    
    # 确保玻璃类型列存在
    if type_column not in table2_clr.columns:
        raise ValueError(f"数据中缺少玻璃类型列: {type_column}")
    
    # 确保分化状态只包含'无风化'和'风化'两个值
    diff_values = table2_clr[diff_column].unique()
    invalid_values = [val for val in diff_values if val not in ['无风化', '风化']]
    if invalid_values:
        raise ValueError(f"分化状态列包含无效值: {invalid_values}")
    
    # 将风化状态映射为更简洁的标签
    table2_clr[diff_column] = table2_clr[diff_column].map({'无风化': '未分化', '风化': '分化'})
    
    # 获取分组均值
    grouped_means = calculate_grouped_means(df, type_column, diff_column, component_columns)
    
    # 计算未分化/分化的均值比
    mean_ratios = {}    
    for glass_type in grouped_means.index.get_level_values(type_column).unique():
        try:
            # 获取未分化样本的均值
            undiff_mean = grouped_means.loc[(glass_type, '未分化'), :]
            # 获取分化样本的均值
            diff_mean = grouped_means.loc[(glass_type, '分化'), :]
            # 计算均值比
            ratio = undiff_mean / diff_mean
            mean_ratios[glass_type] = ratio
        except KeyError:
            print(f"警告: 玻璃类型 {glass_type} 缺少未分化或分化样本数据")
    
    # 转换为数据框
    mean_ratio_df = pd.DataFrame(mean_ratios).T
    mean_ratio_df.index.name = type_column
    mean_ratio_df = mean_ratio_df.reset_index()  # 将类型索引转换为列
    return mean_ratio_df


def main():
    # 设置数据目录路径
    data_dir = parseRelativePath('../../数据/预处理后的数据')
    
    # 读取表单2的CLR变换结果
    clr_path = os.path.join(data_dir, '表单2_CLR变换.csv')
    table2_clr = pd.read_csv(clr_path)
    

    # 计算均值比
    print("正在计算未分化/分化样本的成分均值比...")
    mean_ratio_df = calculate_mean_ratio_by_type_and_diff(table2_clr)
    print("均值比计算完成")
    print(mean_ratio_df)
    
    # 保存均值比结果 

    mean_ratio_path = os.path.join(data_dir, '表单2_CLR变换成分均值比.csv')

    save_df_to_csv(mean_ratio_df, mean_ratio_path)
    print(f"均值比结果已保存至: {mean_ratio_path}")


if __name__ == '__main__':
    main()


