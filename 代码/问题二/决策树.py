#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
决策树分析分类规则脚本

该脚本使用关键特征（氧化钡、氧化铅、氧化钾、二氧化硅、五氧化二磷）构建决策树模型，
并提取分类规则，用于区分铅钡玻璃和高钾玻璃。
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
from sklearn.metrics import classification_report, confusion_matrix
import os
import sys

# 设置中文显示 - 添加更多Windows系统常见中文字体
plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 如果以上字体都不可用，尝试使用系统默认字体
if not plt.rcParams.get('font.family'):
    plt.rcParams['font.family'] = ['sans-serif']
    plt.rcParams['font.sans-serif'] = ['SimHei', 'WenQuanYi Micro Hei', 'Heiti TC', 'sans-serif']


def load_data(file_path):
    """
    加载数据并处理NaN值

    参数:
        file_path: 数据文件路径

    返回:
        X: 特征数据
        y: 标签数据
        feature_names: 特征名称列表
        df: 完整数据框
    """
    try:
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        print(f"成功加载数据，共 {len(df)} 行")

        # 处理NaN值
        initial_count = len(df)
        df = df.dropna()
        if len(df) < initial_count:
            print(f"删除了 {initial_count - len(df)} 行包含NaN的记录")

        # 提取特征和标签
        feature_names = ['氧化钡(BaO)', '氧化铅(PbO)', '氧化钾(K2O)', '二氧化硅(SiO2)', '五氧化二磷(P2O5)']
        X = df[feature_names]
        y = df['类型']

        return X, y, feature_names, df
    except Exception as e:
        print(f"加载数据失败: {e}")
        sys.exit(1)


def train_decision_tree(X_train, y_train, max_depth=None):
    """
    训练决策树模型

    参数:
        X_train: 训练特征数据
        y_train: 训练标签数据
        max_depth: 树的最大深度

    返回:
        clf: 训练好的决策树模型
    """
    clf = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
    clf.fit(X_train, y_train)
    return clf


def evaluate_model(clf, X_test, y_test):
    """
    评估模型性能

    参数:
        clf: 训练好的模型
        X_test: 测试特征数据
        y_test: 测试标签数据
    """
    y_pred = clf.predict(X_test)

    print("\n模型评估结果:")
    print("混淆矩阵:")
    print(confusion_matrix(y_test, y_pred))
    print("\n分类报告:")
    print(classification_report(y_test, y_pred))


def extract_rules(clf, feature_names):
    """
    提取决策规则

    参数:
        clf: 训练好的决策树模型
        feature_names: 特征名称列表

    返回:
        rules: 决策规则字符串
    """
    rules = export_text(clf, feature_names=feature_names)
    print("\n决策规则:")
    print(rules)
    return rules


def visualize_tree(clf, feature_names, class_names, save_path):
    """
    可视化决策树

    参数:
        clf: 训练好的决策树模型
        feature_names: 特征名称列表
        class_names: 类别名称列表
        save_path: 图像保存路径
    """
    plt.figure(figsize=(15, 10))
    plot_tree(clf, 
              feature_names=feature_names, 
              class_names=class_names, 
              filled=True, 
              rounded=True, 
              precision=2)
    plt.title("决策树可视化")
    plt.tight_layout()

    # 确保保存目录存在
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"决策树可视化图已保存至: {save_path}")
    plt.close()


def save_results(df, X, y_pred, clf, feature_names, save_dir):
    """
    保存结果

    参数:
        df: 原始数据框
        X: 特征数据
        y_pred: 预测标签
        clf: 训练好的模型
        feature_names: 特征名称列表
        save_dir: 保存目录
    """
    # 确保保存目录存在
    os.makedirs(save_dir, exist_ok=True)

    # 保存预测结果
    result_df = df.copy()
    result_df['预测类型'] = y_pred
    result_path = os.path.join(save_dir, '决策树预测结果.csv')
    result_df.to_csv(result_path, index=False, encoding='utf-8-sig')
    print(f"预测结果已保存至: {result_path}")

    # 保存特征重要性
    importance_df = pd.DataFrame({
        '特征': feature_names,
        '重要性': clf.feature_importances_
    }).sort_values('重要性', ascending=False)
    importance_path = os.path.join(save_dir, '特征重要性.csv')
    importance_df.to_csv(importance_path, index=False, encoding='utf-8-sig')
    print(f"特征重要性已保存至: {importance_path}")

    # 保存决策规则
    rules = extract_rules(clf, feature_names)
    rules_path = os.path.join(save_dir, '决策规则.txt')
    with open(rules_path, 'w', encoding='utf-8') as f:
        f.write(rules)
    print(f"决策规则已保存至: {rules_path}")


def main():
    """主函数"""
    # 数据文件路径
    data_path = r"c:\Users\30513\Desktop\第三次\结果\问题二\随机森林筛选\关键特征数据.csv"

    # 结果保存目录
    save_dir = r"c:\Users\30513\Desktop\第三次\结果\问题二\决策树分析"

    # 加载数据
    X, y, feature_names, df = load_data(data_path)

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"训练集大小: {len(X_train)}, 测试集大小: {len(X_test)}")

    # 训练决策树模型
    clf = train_decision_tree(X_train, y_train)

    # 评估模型
    evaluate_model(clf, X_test, y_test)

    # 提取决策规则
    rules = extract_rules(clf, feature_names)

    # 可视化决策树
    class_names = sorted(y.unique())
    tree_visual_path = os.path.join(save_dir, '决策树可视化.png')
    visualize_tree(clf, feature_names, class_names, tree_visual_path)

    # 保存所有预测结果
    y_pred = clf.predict(X)
    save_results(df, X, y_pred, clf, feature_names, save_dir)

    print("\n决策树分析完成！")


if __name__ == "__main__":
    main()