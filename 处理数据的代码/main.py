# 导入所有模块
import 补齐表单1缺失数据
import 补齐表单二三缺失数据
import 合并表单1和表单2 
import 剔除不在范围内的数据
import 剔除表单2分类含量不匹配
import 提取xlsx为csv 
from csv_utils import save_df_to_csv, parseRelativePath

import os



xlsx_path = parseRelativePath('../数据/原始数据/附件.xlsx')

df_dict = 提取xlsx为csv.convertXlsxToCsv(xlsx_path)

table1 = df_dict['表单1']
table1 = 补齐表单1缺失数据.处理表单1缺失数据(table1)

table2 = df_dict['表单2']
table2 = 补齐表单二三缺失数据.fill_missing_values_with_zero(table2)
table2 = 剔除不在范围内的数据.filter_valid_data(table2)
table2 = 合并表单1和表单2.merge(table1, table2)
table2 = 剔除表单2分类含量不匹配.remove_abnormal_values(table2)

table3 = df_dict['表单3']
table3 = 补齐表单二三缺失数据.fill_missing_values_with_zero(table3)
table3 = 剔除不在范围内的数据.filter_valid_data(table3)



# 保存处理后的数据
output_dir = parseRelativePath('../数据/预处理后的数据')


os.makedirs(output_dir, exist_ok=True)
# 保存表单1
save_df_to_csv(table1, os.path.join(output_dir, '表单1.csv'))
# 保存表单2
save_df_to_csv(table2, os.path.join(output_dir, '表单2.csv'))
# 保存表单3
save_df_to_csv(table3, os.path.join(output_dir, '表单3.csv'))















