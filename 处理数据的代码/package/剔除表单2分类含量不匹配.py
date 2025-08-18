# 将氧化钾(K2O) 字段为0 ，但是类型为高钾的数据剔除
# 将氧化铅(PbO),氧化钡(BaO) 这两个字段同时为0，但是类型为铅钡的数据剔除

import pandas as pd
import os
from .csv_utils import read_csv_to_df, save_df_to_csv


def remove_abnormal_values(df):
    """
    剔除异常值
    
    参数:
        df: 原始数据DataFrame
        
    返回:
        剔除异常值后的DataFrame
    """
    if df is None or df.empty:
        return None
    
    # 检查是否包含必要的列
    required_columns = ['类型', '氧化钾(K2O)', '氧化铅(PbO)', '氧化钡(BaO)']
    for col in required_columns:
        if col not in df.columns:
            print(f"数据中缺少必要的列: {col}")
            return None
    
    # 原始数据行数
    original_count = len(df)
    
    # 条件1: 剔除氧化钾(K2O)字段为0，但是类型为高钾的数据
    condition1 = (df['氧化钾(K2O)'] == 0) & (df['类型'] == '高钾')
    abnormal_count1 = condition1.sum()
    df = df[~condition1]
    print(f"剔除了{abnormal_count1}行'氧化钾为0但类型为高钾'的数据")
    
    # 条件2: 剔除氧化铅(PbO)和氧化钡(BaO)同时为0，但是类型为铅钡的数据
    condition2 = (df['氧化铅(PbO)'] == 0) & (df['氧化钡(BaO)'] == 0) & (df['类型'] == '铅钡')
    abnormal_count2 = condition2.sum()
    df = df[~condition2]
    print(f"剔除了{abnormal_count2}行'氧化铅和氧化钡同时为0但类型为铅钡'的数据")
    
    # 总共剔除的数据行数
    total_abnormal_count = abnormal_count1 + abnormal_count2
    remaining_count = len(df)
    
    print(f"原始数据共{original_count}行，剔除了{total_abnormal_count}行异常数据，剩余{remaining_count}行有效数据")
    print(f"有效数据占比: {remaining_count/original_count:.2%}")
    
    return df

def main():
    """
    主函数，执行剔除异常值的流程
    """
    # 定义文件路径
    base_dir = parseRelativePath('../数据/预处理后的数据')
    input_file = os.path.join(base_dir, '表单2_有效数据_合并后.csv')
    output_file = os.path.join(base_dir, '表单2_有效数据_合并后_剔除异常值.csv')
    
    # 加载数据
    print("\n===== 开始剔除异常值 =====")
    df = read_csv_to_df(input_file)
    
    # 剔除异常值
    if df is not None:
        cleaned_df = remove_abnormal_values(df)
        
        # 保存结果
        if cleaned_df is not None:
            save_df_to_csv(cleaned_df, output_file)
    
    print("\n===== 异常值剔除完成 =====")

if __name__ == '__main__':
    main()
