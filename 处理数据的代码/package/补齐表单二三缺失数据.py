import os
from .csv_utils import read_csv_to_df, save_df_to_csv, parseRelativePath


def fill_missing_values_with_zero(df):
    """
    将DataFrame中的所有空缺值填充为0
    
    参数:
        df (pandas.DataFrame): 输入的数据
    
    返回:
        pandas.DataFrame: 处理后的数据
    """
    # 统计缺失值数量
     # 统计缺失值数量
    missing_values_count = df.isnull().sum().sum()
    print(f"\n缺失值总数: {missing_values_count}")
    
    # 将所有空缺值填充为0
    df_filled = df.fillna(0)
    return df_filled
    
    # 检查填充后的缺失值数量
    filled_missing_values_count = df_filled.isnull().sum().sum()
    print(f"填充后缺失值总数: {filled_missing_values_count}")
    
    # 显示填充后的数据前5行
    print("\n填充后的数据前5行:")
    print(df_filled.head())
    


if __name__ == "__main__":
    # 设置文件路径
    input_file = parseRelativePath('../数据/预处理后的数据/表单2.csv')
    output_file = parseRelativePath('../数据/预处理后的数据/表单2.csv')
    
    # 读取CSV文件
    df = read_csv_to_df(input_file)
    if df is None:
        exit()
    
    # 调用函数处理数据
    df_filled = fill_missing_values_with_zero(df)
    
    # 保存处理后的文件
    save_success = save_df_to_csv(df_filled, output_file)
    if not save_success:
        exit()
    
