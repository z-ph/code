import os
from .csv_utils import read_csv_to_df, save_df_to_csv, parseRelativePath




def 处理表单1缺失数据(df):
    """
    处理表单1中的缺失数据
    
    参数:
        df (pandas.DataFrame): 输入的数据
    
    返回:
        pandas.DataFrame: 处理后的数据
    """

    color_column = '颜色'

    # 检查颜色列是否存在
    if color_column not in df.columns:
        print(f"错误：未找到'{color_column}'列。请检查数据列名。")
    else:
        # 统计颜色的众数
        color_mode = df[color_column].mode().iloc[0] if not df[color_column].mode().empty else '未知'
        print(f"\n颜色列的众数: {color_mode}")

        # 填充缺失值
        df[color_column] = df[color_column].fillna(color_mode)

    return df

if __name__ == '__main__':
    # 设置文件路径
    input_file = parseRelativePath('../数据/预处理后的数据/表单1.csv')
    # 读取CSV文件
    df = read_csv_to_df(input_file)
    if df is None:
        exit()
    output_file = parseRelativePath('../数据/预处理后的数据/表单1.csv')
    # 调用函数处理数据
    df = 处理表单1缺失数据(df)
    if df is None:
        print("数据处理失败，无法继续处理。")
        exit()
    save_success = save_df_to_csv(df, output_file)
    if not save_success:
        exit()
