# 把表格二作为主要的，在表格二中插入对应的表格一的数据
import pandas as pd
import os
# 解决相对导入问题
if __name__ == '__main__':
    # 当作为脚本直接运行时，添加父目录到Python路径
    import sys
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    sys.path.append(parent_dir)
    from package.csv_utils import parseRelativePath, save_df_to_csv, read_csv_to_df
else:
    # 当作为包的一部分导入时，使用相对导入
    from .csv_utils import parseRelativePath, save_df_to_csv, read_csv_to_df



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
                        table2.at[index, col] = matching_rows.iloc[0][col] # 使用'表面风化'作为分化状态列
    if '文物采样点' in table2.columns:
        # 将备注中包含'未风化点'的样本标记为'无风化'
        table2.loc[table2['文物采样点'].str.contains('未风化点', na=False), '表面风化'] = '无风化'
        print("已根据文物采样点备注信息更新表面风化状态")
    else:
        print("警告: 数据中未找到'文物采样点'列，无法根据备注信息更新表面风化状态")
    return table2

if __name__ == '__main__':
    # 读取表格一（修正路径，指向项目根目录下的数据文件夹）
    table1 = read_csv_to_df(parseRelativePath('../../数据/预处理后的数据/表单1.csv'))
    # 读取表格二（修正路径，指向项目根目录下的数据文件夹）
    table2 = read_csv_to_df(parseRelativePath('../../数据/预处理后的数据/表单2_有效数据.csv'))
    if table1 is None or table2 is None:
        exit()

    # 执行合并操作
    output_path = parseRelativePath('../../数据/预处理后的数据/表单2_有效数据_合并后.csv')

    merged_table = merge(table1,table2)

    if merged_table is None:
        print("合并操作失败")
        exit()
    save_success = save_df_to_csv(merged_table, output_path)
    if not save_success:
        exit()
    print("表单合并操作已完成！")







