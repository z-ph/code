import pandas as pd
import numpy as np
import os
from .csv_utils import read_csv_to_df, save_df_to_csv, parseRelativePath


def clr_transform(df, chemical_cols=None, zero_replacement=0.001):
    """
    对数据框中的化学成分列执行CLR变换

    参数:
        df (pandas.DataFrame): 包含化学成分数据的数据框
        chemical_cols (list): 要进行CLR变换的化学成分列名列表。如果为None，则自动识别数值列
        zero_replacement (float): 用于替换零值的小数值

    返回:
        pandas.DataFrame: 包含CLR变换结果的数据框
    """
    # 如果未提供化学成分列，则自动识别数值列
    if chemical_cols is None:
        # 选择数值型列
        chemical_cols = df.select_dtypes(include=['number']).columns.tolist()
        print(f"自动识别的化学成分列: {chemical_cols}")
    else:
        # 验证提供的列是否存在且为数值型
        invalid_cols = []
        for col in chemical_cols:
            if col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
                invalid_cols.append(col)
        if invalid_cols:
            print(f"警告: 以下列不存在或非数值型，已忽略: {invalid_cols}")
            chemical_cols = [col for col in chemical_cols if col not in invalid_cols]

    # 创建结果数据框
    result_df = df.copy()

    # 处理零值
    df_replaced = df[chemical_cols].replace(0, zero_replacement)

    # 计算几何均值
    geometric_mean = np.exp(np.mean(np.log(df_replaced), axis=1))

    # 执行CLR变换
    for col in chemical_cols:
        clr_col = f"{col}_CLR"
        result_df[clr_col] = np.log(df_replaced[col] / geometric_mean)
    # 删除原始列
    result_df.drop(columns=chemical_cols, inplace=True)


    return result_df


def process_form(form_path, output_path, non_chemical_cols=None):
    """
    处理指定表单，执行CLR变换并保存结果

    参数:
        form_path (str): 表单CSV文件路径
        output_path (str): 结果输出路径
        non_chemical_cols (list): 非化学成分列名列表

    返回:
        bool: 处理是否成功
    """
    # 读取表单数据
    df = read_csv_to_df(form_path)
    if df is None:
        return False

    # 确定化学成分列
    if non_chemical_cols:
        chemical_cols = [col for col in df.columns if col not in non_chemical_cols]
    else:
        chemical_cols = None

    # 执行CLR变换
    clr_df = clr_transform(df, chemical_cols)

    # 保存结果
    return save_df_to_csv(clr_df, output_path)


def main():
    """
    主函数，处理表单2和表单3的CLR变换
    """
    # 定义文件路径
    base_dir = parseRelativePath('../数据/预处理后的数据')
    form2_path = os.path.join(base_dir, '表单2.csv')
    form3_path = os.path.join(base_dir, '表单3.csv')

    # 定义输出路径
    output_dir = parseRelativePath('../数据/预处理后的数据/CLR变换结果')
    form2_output_path = os.path.join(output_dir, '表单2_CLR变换.csv')
    form3_output_path = os.path.join(output_dir, '表单3_CLR变换.csv')

    # 定义非化学成分列
    form2_non_chemical_cols = ['文物采样点', '纹饰', '类型', '颜色', '表面风化']
    form3_non_chemical_cols = ['文物编号', '表面风化']

    # 处理表单2
    print("\n===== 处理表单2 ======")
    form2_success = process_form(form2_path, form2_output_path, form2_non_chemical_cols)
    print(f"表单2处理{'成功' if form2_success else '失败'}")

    # 处理表单3
    print("\n===== 处理表单3 ======")
    form3_success = process_form(form3_path, form3_output_path, form3_non_chemical_cols)
    print(f"表单3处理{'成功' if form3_success else '失败'}")

    if form2_success and form3_success:
        print("\n所有表单处理完成！")
    else:
        print("\n部分表单处理失败，请检查错误信息。")


if __name__ == '__main__':
    main()