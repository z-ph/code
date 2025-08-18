import pandas as pd
import os


def read_csv_to_df(file_path):
    """
    读取CSV文件并返回DataFrame
    
    参数:
        file_path (str): CSV文件的绝对路径
    
    返回:
        pandas.DataFrame: 读取的数据
    """
    try:
        df = pd.read_csv(file_path)
        print(f"成功读取文件: {file_path}")
        return df
    except Exception as e:
        print(f"读取文件失败: {file_path}")
        print(f"错误信息: {str(e)}")
        return None


def save_df_to_csv(df, file_path):
    """
    将DataFrame保存为CSV文件
    
    参数:
        df (pandas.DataFrame): 要保存的数据
        file_path (str): 保存文件的绝对路径
    
    返回:
        bool: 保存是否成功
    """
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 保存文件，使用utf-8-sig编码
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
        print(f"成功保存文件: {file_path}")
        return True
    except Exception as e:
        print(f"保存文件失败: {file_path}")
        print(f"错误信息: {str(e)}")
        return False

def parseRelativePath(path):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), path)

if __name__ == '__main__':
    # 示例用法
    pass