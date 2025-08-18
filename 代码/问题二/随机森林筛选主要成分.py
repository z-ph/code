import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import matplotlib.pyplot as plt
import os
import pandas as pd
import os
# 调整字体
plt.rcParams['font.sans-serif'] = ['SimHei']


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



def load_data(file_path):
    """
    加载数据并进行预处理
    
    参数:
        file_path (str): 数据文件路径
    
    返回:
        tuple: (特征数据, 目标变量, 特征名称)
    """
    # 使用相对路径解析函数获取绝对路径
    abs_file_path = parseRelativePath(file_path)
    
    # 读取数据
    data = pd.read_csv(abs_file_path)
    
    # 假设数据中'类型'列为目标变量，其他化学成分为特征变量
    if '类型' not in data.columns:
        raise ValueError("数据中未找到'类型'列，请检查数据格式")
    
    # 提取特征和目标变量
    X = data.drop('类型', axis=1)
    y = data['类型']
    
    # 处理非数值型特征
    print("特征数据类型:")
    print(X.dtypes)
    
    # 尝试将所有列转换为数值型
    for col in X.columns:
        if X[col].dtype != 'float64' and X[col].dtype != 'int64':
            try:
                X[col] = pd.to_numeric(X[col])
                print(f"成功将列 '{col}' 转换为数值型")
            except ValueError:
                print(f"警告: 无法将列 '{col}' 转换为数值型，将删除该列")
                X = X.drop(col, axis=1)
    
    # 处理缺失值 - 用均值填充
    X = X.fillna(X.mean())
    
    return X, y, X.columns


def train_random_forest(X, y, n_estimators=100, max_depth=None, max_features='sqrt'):
    """
    训练随机森林模型
    
    参数:
        X (pd.DataFrame): 特征数据
        y (pd.Series): 目标变量
        n_estimators (int): 树的数量
        max_depth (int): 树的最大深度
        max_features (str): 每棵树使用的特征数量
    
    返回:
        tuple: (训练好的模型, 训练集准确率, 测试集准确率)
    """
    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # 训练随机森林模型
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        max_features=max_features,
        random_state=42
    )
    model.fit(X_train, y_train)
    
    # 预测并计算准确率
    y_train_pred = model.predict(X_train)
    y_test_pred = model.predict(X_test)
    train_accuracy = accuracy_score(y_train, y_train_pred)
    test_accuracy = accuracy_score(y_test, y_test_pred)
    
    print(f"训练集准确率: {train_accuracy:.4f}")
    print(f"测试集准确率: {test_accuracy:.4f}")
    
    return model, train_accuracy, test_accuracy


def calculate_feature_importance(model, feature_names):
    """
    计算特征重要性
    
    参数:
        model (RandomForestClassifier): 训练好的随机森林模型
        feature_names (list): 特征名称列表
    
    返回:
        pd.DataFrame: 包含特征名称和重要性的DataFrame
    """
    # 计算特征重要性
    importance = model.feature_importances_
    
    # 创建特征重要性DataFrame
    feature_importance = pd.DataFrame({
        '特征': feature_names,
        '重要性': importance
    })
    
    # 按重要性排序
    feature_importance = feature_importance.sort_values('重要性', ascending=False)
    
    return feature_importance


def plot_feature_importance(feature_importance, top_n=10, save_path=None):
    """
    绘制特征重要性条形图
    
    参数:
        feature_importance (pd.DataFrame): 特征重要性DataFrame
        top_n (int): 显示前N个重要特征
        save_path (str): 图像保存路径，若为None则不保存
    """
    # 取前N个重要特征
    top_features = feature_importance.head(top_n)
    
    # 绘制条形图
    plt.figure(figsize=(10, 6))
    plt.barh(top_features['特征'], top_features['重要性'])
    plt.xlabel('重要性')
    plt.ylabel('特征')
    plt.title(f'前{top_n}个重要特征')
    plt.gca().invert_yaxis()  # 使最重要的特征在顶部
    
    # 保存图像
    if save_path:
        abs_save_path = parseRelativePath(save_path)
        plt.savefig(abs_save_path, dpi=300, bbox_inches='tight')
        print(f"特征重要性图已保存至: {abs_save_path}")
    
    plt.close()


def select_key_features(X, feature_importance, top_n=5):
    """
    选择Top N个关键特征
    
    参数:
        X (pd.DataFrame): 原始特征数据
        feature_importance (pd.DataFrame): 特征重要性DataFrame
        top_n (int): 选择前N个特征
    
    返回:
        pd.DataFrame: 仅包含关键特征的数据
    """
    # 获取前N个特征名称
    top_features = feature_importance.head(top_n)['特征'].values
    
    # 选择关键特征
    X_key = X[top_features]
    
    return X_key


def save_feature_importance(feature_importance, save_path):
    """
    保存特征重要性结果到CSV文件
    
    参数:
        feature_importance (pd.DataFrame): 特征重要性DataFrame
        save_path (str): 保存路径
    """
    abs_save_path = parseRelativePath(save_path)
    feature_importance.to_csv(abs_save_path, index=False, encoding='utf-8-sig')
    print(f"特征重要性结果已保存至: {abs_save_path}")


def save_key_features(X_key, y, save_path):
    """
    保存关键特征数据到CSV文件
    
    参数:
        X_key (pd.DataFrame): 关键特征数据
        y (pd.Series): 目标变量
        save_path (str): 保存路径
    """
    abs_save_path = parseRelativePath(save_path)
    # 合并特征和目标变量
    key_data = pd.concat([X_key, y.reset_index(drop=True)], axis=1)
    key_data.to_csv(abs_save_path, index=False, encoding='utf-8-sig')
    print(f"关键特征数据已保存至: {abs_save_path}")


def main():
    """
    主函数，执行随机森林特征选择流程
    """
    # 数据路径
    data_path = '../../数据/预处理后的数据/表单2.csv'
    
    # 加载数据
    print("正在加载数据...")
    X, y, feature_names = load_data(data_path)
    print(f"成功加载数据，共 {X.shape[0]} 行，{X.shape[1]} 个特征")
    
    # 训练随机森林模型
    print("\n正在训练随机森林模型...")
    model, train_acc, test_acc = train_random_forest(X, y)
    
    # 计算特征重要性
    print("\n正在计算特征重要性...")
    feature_importance = calculate_feature_importance(model, feature_names)
    print("特征重要性排序:")
    print(feature_importance)
    
    # 绘制特征重要性图
    print("\n正在绘制特征重要性图...")
    plot_feature_importance(feature_importance, top_n=10, save_path='./img/特征重要性图.png')
    
    # 选择关键特征
    top_n = 5
    print(f"\n正在选择前 {top_n} 个关键特征...")
    X_key = select_key_features(X, feature_importance, top_n=top_n)
    print(f"关键特征: {', '.join(X_key.columns)}")
    
    # 保存结果
    print("\n正在保存结果...")
    save_feature_importance(feature_importance, './特征重要性结果.csv')
    save_key_features(X_key, y, './关键特征数据.csv')
    
    print("\n随机森林特征选择完成!")


if __name__ == '__main__':
    main()