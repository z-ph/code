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

specified_features = ['氧化钡(BaO)', '氧化铅(PbO)', '氧化钾(K2O)', '二氧化硅(SiO2)', '五氧化二磷(P2O5)', '氧化锶(SrO)']


def load_data(file_path):
    """
    加载数据并筛选无风化数据

    参数:
        file_path (str): 数据文件路径

    返回:
        tuple: (铅钡无风化数据, 高钾无风化数据)
    """
    # 读取数据
    try:
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        print(f"成功读取文件: {file_path}")
    except Exception as e:
        print(f"读取文件失败: {file_path}")
        print(f"错误信息: {e}")
        return None, None

    # 筛选无风化数据
    weathered_free_df = df[df['表面风化'] == '无风化']

    # 按类型分开
    lead_barium_df = weathered_free_df[weathered_free_df['类型'] == '铅钡']
    high_potassium_df = weathered_free_df[weathered_free_df['类型'] == '高钾']

    return lead_barium_df, high_potassium_df


def perform_kmeans_clustering(data, n_clusters=3, random_state=42):
    """
    执行K-Means聚类

    参数:
        data (pd.DataFrame): 输入数据
        n_clusters (int): 聚类数量
        random_state (int): 随机种子

    返回:
        tuple: (聚类标签, 聚类中心, 轮廓系数)
    """
    from sklearn.cluster import KMeans

    # 提取特征
    X = data[specified_features].values

    # 标准化数据
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 执行K-Means聚类
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state)
    labels = kmeans.fit_predict(X_scaled)

    # 计算轮廓系数
    silhouette_avg = silhouette_score(X_scaled, labels)

    return labels, kmeans.cluster_centers_, silhouette_avg


def determine_optimal_clusters(data, max_clusters=10):
    """
    确定最优聚类数量

    参数:
        data (pd.DataFrame): 输入数据
        max_clusters (int): 最大聚类数量

    返回:
        int: 最优聚类数量
    """
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    import matplotlib.pyplot as plt

    # 提取特征并标准化
    X = data[specified_features].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    silhouette_scores = []

    # 尝试不同的聚类数量
    for n_clusters in range(2, max_clusters + 1):
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        labels = kmeans.fit_predict(X_scaled)
        silhouette_avg = silhouette_score(X_scaled, labels)
        silhouette_scores.append(silhouette_avg)
        print(f"聚类数量: {n_clusters}, 轮廓系数: {silhouette_avg:.4f}")

    # 绘制轮廓系数图
    plt.figure(figsize=(10, 6))
    plt.plot(range(2, max_clusters + 1), silhouette_scores, marker='o')
    plt.title('轮廓系数法确定最优聚类数量')
    plt.xlabel('聚类数量')
    plt.ylabel('轮廓系数')
    plt.grid(True)

    # 保存图像
    img_path = parseRelativePath('../../结果/问题二/k-means聚类/KMeans_silhouette_scores.png')
    plt.savefig(img_path, dpi=300, bbox_inches='tight')
    print(f"轮廓系数图已保存至: {img_path}")
    plt.close()

    # 选择轮廓系数最大的聚类数量
    optimal_clusters = silhouette_scores.index(max(silhouette_scores)) + 2  # +2 因为从2开始
    print(f"最优聚类数量: {optimal_clusters}")

    return optimal_clusters


def analyze_clusters(data, labels, centers, feature_names):
    """
    分析聚类结果

    参数:
        data (pd.DataFrame): 原始数据
        labels (np.array): 聚类标签
        centers (np.array): 聚类中心
        feature_names (list): 特征名称

    返回:
        pd.DataFrame: 聚类分析结果
    """
    # 将标签添加到数据中
    data_with_labels = data.copy()
    data_with_labels['聚类标签'] = labels

    # 计算每个聚类的特征平均值
    cluster_analysis = []
    for i in range(len(centers)):
        cluster_data = data_with_labels[data_with_labels['聚类标签'] == i]
        cluster_size = len(cluster_data)

        # 创建聚类分析记录
        analysis_record = {'聚类标签': i, '样本数量': cluster_size}

        # 添加特征中心值（使用原始数据的均值，而不是标准化后的值）
        for j, feature in enumerate(feature_names):
            # 由于中心是标准化后的值，我们需要反标准化
            scaler = StandardScaler()
            scaler.fit(data[feature].values.reshape(-1, 1))
            original_center = scaler.inverse_transform(centers[i, j].reshape(-1, 1))[0, 0]
            analysis_record[f'{feature}_中心值'] = original_center

            # 计算原始数据中该聚类的平均值
            analysis_record[f'{feature}_平均值'] = cluster_data[feature].mean()

        cluster_analysis.append(analysis_record)

    return pd.DataFrame(cluster_analysis)


if __name__ == '__main__':
    # 加载数据
    data_path = parseRelativePath('../../数据/预处理后的数据/表单2.csv')
    lead_barium_data, high_potassium_data = load_data(data_path)

    if lead_barium_data is None or high_potassium_data is None:
        print("数据加载失败，程序退出。")
        exit()

    print(f"铅钡无风化样本数量: {len(lead_barium_data)}")
    print(f"高钾无风化样本数量: {len(high_potassium_data)}")

    # 对铅钡数据进行聚类
    print("\n===== 铅钡数据聚类分析 ======")
    if len(lead_barium_data) > 0:
        optimal_lead_barium_clusters = determine_optimal_clusters(lead_barium_data)
        lead_barium_labels, lead_barium_centers, lead_barium_silhouette = perform_kmeans_clustering(
            lead_barium_data, n_clusters=optimal_lead_barium_clusters
        )
        print(f"铅钡数据聚类轮廓系数: {lead_barium_silhouette:.4f}")

        # 分析聚类结果
        lead_barium_analysis = analyze_clusters(
            lead_barium_data, lead_barium_labels, lead_barium_centers, specified_features
        )
        print("铅钡数据聚类分析结果:")
        print(lead_barium_analysis)

        # 保存聚类结果
        lead_barium_result = lead_barium_data.copy()
        lead_barium_result['聚类标签'] = lead_barium_labels
        lead_barium_output_path = parseRelativePath('../../结果/问题二/k-means聚类/铅钡_KMeans聚类结果.csv')
        lead_barium_result.to_csv(lead_barium_output_path, index=False, encoding='utf-8-sig')
        print(f"铅钡聚类结果已保存至: {lead_barium_output_path}")

        # 保存聚类分析结果
        lead_barium_analysis_path = parseRelativePath('../../结果/问题二/k-means聚类/铅钡_KMeans聚类分析.csv')
        lead_barium_analysis.to_csv(lead_barium_analysis_path, index=False, encoding='utf-8-sig')
        print(f"铅钡聚类分析结果已保存至: {lead_barium_analysis_path}")
    else:
        print("没有足够的铅钡无风化样本进行聚类分析。")

    # 对高钾数据进行聚类
    print("\n===== 高钾数据聚类分析 ======")
    if len(high_potassium_data) > 0:
        optimal_high_potassium_clusters = determine_optimal_clusters(high_potassium_data)
        high_potassium_labels, high_potassium_centers, high_potassium_silhouette = perform_kmeans_clustering(
            high_potassium_data, n_clusters=optimal_high_potassium_clusters
        )
        print(f"高钾数据聚类轮廓系数: {high_potassium_silhouette:.4f}")

        # 分析聚类结果
        high_potassium_analysis = analyze_clusters(
            high_potassium_data, high_potassium_labels, high_potassium_centers, specified_features
        )
        print("高钾数据聚类分析结果:")
        print(high_potassium_analysis)

        # 保存聚类结果
        high_potassium_result = high_potassium_data.copy()
        high_potassium_result['聚类标签'] = high_potassium_labels
        high_potassium_output_path = parseRelativePath('../../结果/问题二/k-means聚类/高钾_KMeans聚类结果.csv')
        high_potassium_result.to_csv(high_potassium_output_path, index=False, encoding='utf-8-sig')
        print(f"高钾聚类结果已保存至: {high_potassium_output_path}")

        # 保存聚类分析结果
        high_potassium_analysis_path = parseRelativePath('../../结果/问题二/k-means聚类/高钾_KMeans聚类分析.csv')
        high_potassium_analysis.to_csv(high_potassium_analysis_path, index=False, encoding='utf-8-sig')
        print(f"高钾聚类分析结果已保存至: {high_potassium_analysis_path}")
    else:
        print("没有足够的高钾无风化样本进行聚类分析。")

    print("\nK-Means聚类分析完成。")