# 卡方检验实现
# 数据分类和汇总以及假设检验的完整实现

import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency
import os



def parseRelativePath(path):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), path)



def load_data(file_path):
    """
    加载数据文件
    
    参数:
        file_path: 数据文件路径
    
    返回:
        df: 加载后的DataFrame
    """
    try:
        # 使用utf-8-sig编码读取CSV文件
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        print(f"成功加载数据，共{len(df)}行")
        return df
    except Exception as e:
        print(f"加载数据失败: {e}")
        return None


def create_contingency_tables(df, factors, weathering_column='表面风化'):
    """
    构建风化和各因素的列联表
    
    参数:
        df: 数据DataFrame
        factors: 要分析的因素列表
        weathering_column: 风化情况的列名
    
    返回:
        tables: 包含各因素列联表的字典
    """
    tables = {}

    for factor in factors:
        if factor not in df.columns or weathering_column not in df.columns:
            print(f"数据中缺少'{factor}'或'{weathering_column}'列")
            continue

        # 构建列联表
        table = pd.crosstab(df[weathering_column], df[factor])
        tables[factor] = table
        print(f"已创建{factor}与{weathering_column}的列联表")

    return tables


def perform_chi_square_test(tables, output_dir=None):
    """
    对列联表执行卡方检验
    
    参数:
        tables: 包含各因素列联表的字典
        output_dir: 结果输出目录
    
    返回:
        results: 包含各因素检验结果的字典
    """
    results = {}

    for factor, table in tables.items():
        try:
            # 执行卡方检验
            chi2, p, dof, expected = chi2_contingency(table)
            results[factor] = {
                'chi2': chi2,
                'p': p,
                'dof': dof,
                'expected': expected
            }

            # 打印结果
            print(f"\n===== {factor}卡方检验结果 =====")
            # print(f"列联表:\n{table}")
            # print(f"期望值:\n{expected}")
            print(f"卡方值: {chi2:.4f}")
            print(f"自由度: {dof}")
            print(f"P值: {p:.4f}")
            # print(f"假设检验结果: {'拒绝原假设' if p < 0.05 else '接受原假设'}")

            # 保存结果到文件
            if output_dir is not None:
                os.makedirs(output_dir, exist_ok=True)
                base_path = os.path.join(output_dir, f"{factor}")

                # 保存列联表
                table.index.name = ''  # 设置行索引名称为空
                table.to_csv(f"{base_path}_列联表.csv", encoding='utf-8-sig')
                # print(f"已将{factor}列联表保存到: {base_path}_列联表.csv")

                # 保存期望值
                # expected_df = pd.DataFrame(expected, index=table.index, columns=table.columns)
                # expected_df.index.name = ''  # 设置行索引名称为空
                # expected_df.to_csv(f"{base_path}_期望值.csv", encoding='utf-8-sig')
                # print(f"已将{factor}期望值表格保存到: {base_path}_期望值.csv")

                # 保存统计量
                stats_df = pd.DataFrame({
                    '卡方值': [chi2],
                    'P值': [p],
                    '自由度': [dof],
                    '假设检验结果': ['拒绝原假设' if p < 0.05 else '接受原假设']
                })
                stats_df.to_csv(f"{base_path}_统计量.csv", encoding='utf-8-sig', index=False)
                # print(f"已将{factor}统计量保存到: {base_path}_统计量.csv")

        except Exception as e:
            print(f"执行{factor}卡方检验时出错: {e}")
            results[factor] = None

    return results


def main(file_path):
    """
    主函数，执行卡方检验的完整流程
    """

    # 加载数据
    df = load_data(file_path)
    if df is None:
        return

    # 定义要分析的因素
    factors = ['类型', '颜色', '纹饰']
    output_dir = parseRelativePath('../../结果/问题一/卡方检验结果')

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    print(f"结果将保存到: {output_dir}")

    # 为所有数据创建列联表并进行检验
    print("\n===== 所有数据检验 =====")
    all_tables = create_contingency_tables(df, factors)
    all_results = perform_chi_square_test(all_tables, output_dir)


    print("\n卡方检验完成")


if __name__ == '__main__':
    # 使用合并后的表单数据
    file_path = parseRelativePath('../../数据/预处理后的数据/表单1.csv')
    main(file_path)