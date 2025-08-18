# 把表格二作为主要的，在表格二中插入对应的表格一的数据
import pandas as pd
import os
from .csv_utils import parseRelativePath, save_df_to_csv,read_csv_to_df



def merge(table1,table2):


    """
    合并表单1和表单2的数据
    功能：给表单二添加纹饰、类型、颜色、表面风化字段，并从表单一中提取对应数据
    """
    # 创建需要添加的字段并初始化为空
    new_columns = ['纹饰', '类型', '颜色', '表面风化']
    for col in new_columns:
        table2[col] = ''
    
    # 表单一使用'文物编号'字段，表单二使用'文物采样点'字段
    # 遍历表单二中的每一行
    for index, row in table2.iterrows():
        # 获取当前行的文物采样点
        artifact_sample = row.get('文物采样点')
        
        # 提取数字部分作为匹配依据（去除'部位'等后缀）
        if artifact_sample and not pd.isna(artifact_sample):
            # 提取数字部分
            # 提取数字部分
            import re
            match = re.search(r'\d+', str(artifact_sample))
            if match:
                artifact_id = match.group()
                
                # 在表单一中查找对应的文物编号
                matching_rows = table1[table1['文物编号'] == int(artifact_id)]
            
            # 如果找到匹配的行
            if not matching_rows.empty:
                # 提取表单一中的对应字段值并填充到表单二中
                for col in new_columns:
                    if col in table1.columns:
                        table2.at[index, col] = matching_rows.iloc[0][col]
    return table2

if __name__ == '__main__':
    # 读取表格一
    table1 = read_csv_to_df(parseRelativePath('../数据/预处理后的数据/表单1.csv'))
    # 读取表格二
    table2 = read_csv_to_df(parseRelativePath('../数据/预处理后的数据/表单2_有效数据.csv'))
    if table1 is None or table2 is None:
        exit()

    # 执行合并操作
    output_path = parseRelativePath('../数据/预处理后的数据/表单2_有效数据_合并后.csv')

    merged_table = merge(table1,table2)

    if merged_table is None:
        print("合并操作失败")
        exit()
    save_success = save_df_to_csv(merged_table, output_path)
    if not save_success:
        exit()
    print("表单合并操作已完成！")







