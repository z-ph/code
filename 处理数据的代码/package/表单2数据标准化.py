# 对表单2.csv采取minmax标准化
# 对所有数值型特征进行minmax标准化
import pandas as pd
from csv_utils import read_csv_to_df,save_df_to_csv,parseRelativePath
from sklearn.preprocessing import MinMaxScaler


def minmax_standardization(df):
    """
    对表单数据进行minmax标准化处理

    参数:
    df: pd.DataFrame - 输入数据
    """
  

    # 获取数值型特征列
    numeric_columns = df.select_dtypes(include=['float64', 'int64']).columns.tolist()

    # 初始化MinMaxScaler
    scaler = MinMaxScaler()

    # 对数值型特征进行标准化
    df[numeric_columns] = scaler.fit_transform(df[numeric_columns])

    return df


if __name__ == '__main__':
    # 定义输入和输出文件路径
    input_file = parseRelativePath("../../数据/预处理后的数据/表单2.csv")
    output_file = parseRelativePath("../../数据/预处理后的数据/表单2_minmax标准化.csv")
    # 读取数据
    df = read_csv_to_df(input_file)
    # 执行minmax标准化
    df = minmax_standardization(df)
    # 保存结果
    save_df_to_csv(df, output_file)
    print(f"minmax标准化完成，结果已保存至: {output_file}")
