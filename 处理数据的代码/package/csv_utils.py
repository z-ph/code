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

def parseRelativePath(path, base_dir=None):
    import inspect
    import os
    """
    将相对路径转换为绝对路径，并确保目录存在
    
    参数:
        path (str): 相对路径
        base_dir (str, optional): 基准目录。如果未指定，则自动获取调用方模块的目录
    
    返回:
        str: 转换后的绝对路径
    """
    if base_dir is None:
        try:
            # 获取调用栈信息
            stack = inspect.stack()
            # 找到调用该函数的模块信息 (通常是栈中的第三个元素)
            caller_frame = stack[1]
            caller_module = inspect.getmodule(caller_frame[0])
            # 获取调用方模块的文件路径
            caller_file_path = caller_module.__file__
            # 获取调用方模块所在目录
            base_dir = os.path.dirname(os.path.abspath(caller_file_path))
        except (IndexError, AttributeError, TypeError):
            # 如果无法获取调用方信息，则使用当前文件所在目录
            base_dir = os.path.dirname(os.path.abspath(__file__))
    # 获取绝对路径
    abs_path = os.path.normpath(os.path.join(base_dir, path))
    
    # 确保目录存在
    dir_path = os.path.dirname(abs_path)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)
    
    return abs_path

if __name__ == '__main__':
    # 示例用法
    pass