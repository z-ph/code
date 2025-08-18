import pandas as pd
import os
from .csv_utils import save_df_to_csv,parseRelativePath


def convertXlsxToCsv(xlsx_path):
    """
    将xlsx文件转换为df
    """
    print(f'Excel文件路径: {xlsx_path}')




    # 读取Excel文件中的所有sheet
    xls = pd.ExcelFile(xlsx_path)
    sheet_names = xls.sheet_names
    df_dict = {}

    # 遍历每个sheet并保存为CSV文件
    for sheet_name in sheet_names:
        # 读取当前sheet数据
        df = pd.read_excel(xls, sheet_name=sheet_name)
        df_dict[sheet_name] = df

    return df_dict

if __name__ == '__main__':
    # 设置文件路径
    xlsx_path = parseRelativePath('../数据/原始数据/附件.xlsx')
    df_dict = convertXlsxToCsv(xlsx_path)
    output_dir = parseRelativePath('../数据/预处理后的数据')
    # 创建输出目录（如果不存在）
    os.makedirs(output_dir, exist_ok=True)
    # 保存df到csv
    for sheet_name, df in df_dict.items():
        # 定义输出路径
        output_path = parseRelativePath(f'{output_dir}/{sheet_name}.csv')
        # 保存df到csv
        save_df_to_csv(df,output_path)
    print('所有sheet已转换为csv文件')



