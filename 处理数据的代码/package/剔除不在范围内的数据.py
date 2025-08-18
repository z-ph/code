# 对于表单2 ，将第二列及第二列以后的数据相加，得到的数据如果不在85到105之间，则剔除

import pandas as pd
import os
from .csv_utils import save_df_to_csv,read_csv_to_df,parseRelativePath



def filter_valid_data(df):
    """
    筛选有效数据
    
    参数:
        df: 表单2数据DataFrame
        
    返回:
        筛选后的有效数据DataFrame
    """
    if df is None or df.empty:
        return None
    

    component_columns = df.columns

    # 筛选出数值型列
    numeric_columns = df[component_columns].select_dtypes(include=['number']).columns
    if len(numeric_columns) == 0:
        print("表单2数据中没有数值型列，无法进行计算")
        return None

    # 计算每行的总和
    df['成分总和'] = df[numeric_columns].sum(axis=1)
    
    # 筛选出有效数据
    valid_df = df[(df['成分总和'] >= 85) & (df['成分总和'] <= 105)]
    
    # 计算剔除的数量
    removed_count = len(df) - len(valid_df)
    print(f"剔除了{removed_count}行无效数据，保留了{len(valid_df)}行有效数据")
    print(f"有效数据占比: {len(valid_df)/len(df):.2%}")
    
    # 删除临时列
    valid_df = valid_df.drop('成分总和', axis=1)
    
    return valid_df

def main():
    """
    主函数，执行剔除无效数据的流程
    """
    # 定义文件路径
    base_dir = parseRelativePath('../数据/预处理后的数据')
    form2_path = os.path.join(base_dir, '表单2.csv')
    output_path = os.path.join(base_dir, '表单2_有效数据.csv')
    
    # 加载数据
    print("\n===== 处理表单2 =====")
    form2_df = read_csv_to_df(form2_path)
    
    # 筛选有效数据
    if form2_df is not None:
        valid_form2_df = filter_valid_data(form2_df)
        
        # 保存有效数据
        if valid_form2_df is not None:
            save_df_to_csv(valid_form2_df, output_path)
    
    print("\n无效数据剔除完成")

if __name__ == '__main__':
    main()