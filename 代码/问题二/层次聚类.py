import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from sklearn.metrics import silhouette_score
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


# 确保img目录存在
os.makedirs('./img', exist_ok=True)
from sklearn.preprocessing import StandardScaler

# 设置中文显示 - 使用Windows系统常用中文字体
plt.rcParams["font.family"] = ["Microsoft YaHei", "SimHei", "SimSun", "KaiTi"]
plt.rcParams['axes.unicode_minus'] = False


# 提取指定的化学成分作为特征

specified_features = ['氧化钡(BaO)', '氧化铅(PbO)', '氧化钾(K2O)', '二氧化硅(SiO2)' ]
def load_data(file_path, type_filter=None, weathered_filter=None):
    """
    加载预处理后的数据，并可选择筛选特定类型和表面风化的数据
    
    参数:
        file_path: 数据文件路径
        type_filter: 类型筛选条件，可选值为'高钾'或'铅钡'，默认为None(不筛选)
        weathered_filter: 表面风化筛选条件，可选值为'无风化'或'风化'，默认为None(不筛选)
    
    返回:
        data: 筛选后的DataFrame
        features: 用于聚类的特征数据（仅包含指定的五个化学成分）
    """
    data = pd.read_csv(file_path, encoding='utf-8-sig')
    
    # 筛选数据
    if type_filter is not None:
        data = data[data['类型'] == type_filter]
        print(f'已筛选出{type_filter}玻璃数据，共 {len(data)} 行')
    
    if weathered_filter is not None:
        # 假设数据中有'表面风化'列，值为'无风化'或'风化'
        if '表面风化' not in data.columns:
            print('警告: 数据中未找到\'表面风化\'列，将使用所有数据')
        else:
            data = data[data['表面风化'] == weathered_filter]
            print(f'已筛选出{weathered_filter}数据，共 {len(data)} 行')
    

    
    # 检查数据中是否包含所有指定的特征
    missing_features = [feat for feat in specified_features if feat not in data.columns]
    if missing_features:
        print(f'警告: 数据中缺少以下指定特征: {missing_features}')
        # 只选择存在的特征
        available_features = [feat for feat in specified_features if feat in data.columns]
        features = data[available_features]
        print(f'使用可用的特征: {available_features}')
    else:
        features = data[specified_features]
        print(f'使用指定的五个特征: {specified_features}')
    
    return data, features


def perform_hierarchical_clustering(features, linkage_method='average', metric='euclidean'):

    """
    执行层次聚类
    
    参数:
        features: 用于聚类的特征数据
        linkage_method:  linkage方法，默认为'average'(类平均法)
        metric: 距离度量，默认为'euclidean'(欧氏距离)
    
    返回:
        Z: 聚类结果矩阵
    """
    # 第二步: 距离度量选择 - 欧氏距离
    # 第三步: 层次聚类步骤 - 使用类平均法
    # 第二步: 距离度量选择 - 欧氏距离
    # 第三步: 层次聚类步骤 - 使用类平均法
    Z = linkage(features, method=linkage_method, metric=metric)
    return Z


def plot_dendrogram(Z, data, title='层次聚类树状图', save_path='层次聚类树状图.png'):
    # 确保保存路径在img目录下
    save_path = os.path.join('./img', save_path)
    """
    绘制层次聚类树状图，使用文物采样点作为标识
    
    参数:
        Z: 聚类结果矩阵
        data: 包含文物采样点信息的DataFrame
        title: 图表标题
        save_path: 图表保存路径
    """
    plt.figure(figsize=(15, 8))
    
    # 检查是否有采样点列
    if '文物采样点' in data.columns:
        labels = data['文物采样点'].values
        print(f'使用文物采样点作为树状图标识')
    else:
        labels = [f'样本{i}' for i in range(len(data))]
        print(f'数据中未找到"文物采样点"列，使用默认标识')
        
    dendrogram(Z, leaf_rotation=90, leaf_font_size=8, labels=labels)
    plt.title(title)
    plt.xlabel('文物采样点')
    plt.ylabel('距离')
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)


def determine_optimal_clusters(Z, features, max_clusters=10, save_path='轮廓系数图.png'):
    # 确保保存路径在img目录下
    save_path = os.path.join('./img', save_path)
    """
    确定最佳聚类数
    
    参数:
        Z: 聚类结果矩阵
        features: 用于聚类的特征数据
        max_clusters: 最大聚类数
        save_path: 轮廓系数图保存路径
    
    返回:
        optimal_clusters: 最佳聚类数
    """
    # 确定最佳聚类数
    silhouette_scores = []
    
    for k in range(2, max_clusters + 1):
        clusters = fcluster(Z, k, criterion='maxclust')
        score = silhouette_score(features, clusters)
        silhouette_scores.append(score)
        print(f'聚类数 {k}: 轮廓系数 = {score:.4f}')
    
    # 找到轮廓系数最大的聚类数
    optimal_clusters = np.argmax(silhouette_scores) + 2  # +2因为从k=2开始
    print(f'最佳聚类数: {optimal_clusters}')
    
    # 绘制轮廓系数图
    plt.figure(figsize=(10, 6))
    plt.plot(range(2, max_clusters + 1), silhouette_scores, marker='o')
    plt.axvline(x=optimal_clusters, color='r', linestyle='--')
    plt.title('轮廓系数与聚类数关系图')
    plt.xlabel('聚类数')
    plt.ylabel('轮廓系数')
    plt.savefig(save_path, dpi=300)
    
    return optimal_clusters


def subcluster_analysis(data, clusters, type_name):
    """
    亚类划分分析
    
    参数:
        data: 原始数据
        clusters: 聚类结果
        type_name: 玻璃类型名称
    
    返回:
        df: 亚类划分结果

    """
    # 亚类划分结果分析
    data['聚类标签'] = clusters
    
    # 输出统计信息
    print(f"\n{type_name}玻璃亚类划分结果:")
    subcluster_results = {}
    
    # 获取所有聚类标签，并重新编号为1,2,3...
    unique_clusters = sorted(data['聚类标签'].unique())
    cluster_mapping = {cluster: i+1 for i, cluster in enumerate(unique_clusters)}
    
    # 按聚类标签分组
    cluster_groups = data.groupby('聚类标签')
    
    for cluster_id, group in cluster_groups:
        subcluster_id = cluster_mapping[cluster_id]
        print(f'\n{type_name}玻璃 - 亚类{subcluster_id}:')
        print(f'样本数量: {len(group)}')
        
        # 计算主要特征的平均值
        # 使用指定的化学成分作为关键特征
        key_features = specified_features

        
        if key_features:
            feature_means = group[key_features].mean()
            print('关键特征平均值:')
            for feat, mean in feature_means.items():
                print(f'  {feat}: {mean:.4f}')
                
            # 保存亚类特征
            subcluster_key = f'{type_name}_亚类{subcluster_id}'
            subcluster_results[subcluster_key] = {
                '样本数量': len(group),
                '特征均值': feature_means.to_dict()
            }
    

    subcluster_df = pd.DataFrame.from_dict(subcluster_results, orient='index')

    return subcluster_df


def main():
    """
    主函数，分别对铅钡和高钾玻璃的无风化数据执行层次聚类分析
    """
    # 数据文件路径
    file_path = parseRelativePath('../../数据/预处理后的数据/表单2.csv')
    output_dir = parseRelativePath('../../结果/问题二/层次聚类/')


    # 分别处理铅钡玻璃和高钾玻璃的无风化数据
    for glass_type in ['铅钡', '高钾']:
        print(f'\n===== 开始分析{glass_type}玻璃的无风化数据 =====')
        
        # 加载无风化的特定类型玻璃数据
        data, features = load_data(file_path, type_filter=glass_type, weathered_filter='无风化')
        
        if len(data) == 0:
            print(f'警告: 未找到{glass_type}玻璃的无风化数据，跳过分析')
            continue
        
        # 执行层次聚类 (使用类平均法)
        Z = perform_hierarchical_clustering(features, linkage_method='average', metric='euclidean')
        print(f'{glass_type}玻璃层次聚类完成')
        
        # 绘制树状图
        plot_dendrogram(Z, data, title=f'{glass_type}玻璃层次聚类树状图', save_path=os.path.join(output_dir, f'{glass_type}玻璃层次聚类树状图.png'))
        
        # 确定最佳聚类数
        optimal_clusters = determine_optimal_clusters(
            Z, features, max_clusters=10, save_path=os.path.join(output_dir, f'{glass_type}玻璃轮廓系数图.png')
        )
        
        # 获取聚类标签
        clusters = fcluster(Z, optimal_clusters, criterion='maxclust')
        
        # 亚类划分分析
        subcluster_df = subcluster_analysis(data, clusters, glass_type)

        
        # 保存完整分析结果
        data.to_csv(os.path.join(output_dir, f'{glass_type}玻璃层次聚类分析结果.csv'), encoding='utf-8-sig')
        print(f'{glass_type}玻璃完整分析结果已保存至 {os.path.join(output_dir, f"{glass_type}玻璃层次聚类分析结果.csv")}')
        
        # 保存亚类划分结果
        subcluster_df.to_csv(os.path.join(output_dir, f'{glass_type}玻璃亚类划分结果.csv'), encoding='utf-8-sig')
        print(f'{glass_type}玻璃亚类划分结果已保存至 {os.path.join(output_dir, f"{glass_type}玻璃亚类划分结果.csv")}')
    
    print('\n===== 所有分析完成 =====')


if __name__ == '__main__':
    main()
    