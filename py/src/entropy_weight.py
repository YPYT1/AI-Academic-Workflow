"""熵权法计算模块"""
import pandas as pd
import numpy as np
from data_loader import get_merged_city_data
from config import COASTAL_CITIES, INLAND_CITIES


def normalize_data(df, columns, positive=True):
    """
    数据标准化（极差标准化）
    positive: True为正向指标，False为负向指标
    """
    result = df.copy()
    for col in columns:
        min_val = df[col].min()
        max_val = df[col].max()
        if max_val == min_val:
            result[col] = 0.5
        elif positive:
            result[col] = (df[col] - min_val) / (max_val - min_val)
        else:
            result[col] = (max_val - df[col]) / (max_val - min_val)
    return result


def entropy_weight(df, columns):
    """
    熵权法计算权重
    返回：各指标权重字典、信息熵值、差异系数
    """
    n = len(df)  # 样本数
    m = len(columns)  # 指标数
    
    # 标准化后的数据
    normalized = df[columns].copy()
    
    # 计算各指标的比重
    P = normalized.copy()
    for col in columns:
        col_sum = normalized[col].sum()
        if col_sum == 0:
            P[col] = 1 / n
        else:
            P[col] = normalized[col] / col_sum
    
    # 计算信息熵
    k = 1 / np.log(n)  # 常数
    entropy = {}
    for col in columns:
        # 处理0值，避免log(0)
        p_col = P[col].replace(0, 1e-10)
        entropy[col] = -k * (p_col * np.log(p_col)).sum()
    
    # 计算差异系数
    diff_coef = {col: 1 - entropy[col] for col in columns}
    
    # 计算权重
    total_diff = sum(diff_coef.values())
    weights = {col: diff_coef[col] / total_diff for col in columns}
    
    return weights, entropy, diff_coef


def calculate_comprehensive_score(df, columns, weights):
    """计算综合得分"""
    score = pd.Series(0.0, index=df.index)
    for col in columns:
        score += df[col] * weights[col]
    return score


def run_entropy_analysis():
    """运行熵权法分析"""
    # 加载数据
    df = get_merged_city_data()
    
    # 填充缺失值（用均值填充）
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
    
    # 定义指标体系
    # 一级指标：产业发展、社会保障、农业生产、基础设施
    indicators = {
        '产业发展': {
            'columns': ['GDP总量', '第一产业增加值', '第二产业增加值', '第三产业增加值', '人均GDP'],
            'positive': [True, True, True, True, True]
        },
        '社会保障': {
            'columns': ['农村居民人均可支配收入'],
            'positive': [True]
        },
        '农业生产': {
            'columns': ['粮食产量', '茶叶产量', '水果产量', '水产品产量'],
            'positive': [True, True, True, True]
        },
        '基础设施': {
            'columns': ['公路通车里程'],
            'positive': [True]
        }
    }
    
    # 所有指标列
    all_columns = []
    for cat in indicators.values():
        all_columns.extend(cat['columns'])
    
    # 数据标准化
    normalized_df = df.copy()
    for cat_name, cat_info in indicators.items():
        for i, col in enumerate(cat_info['columns']):
            if col in df.columns:
                positive = cat_info['positive'][i]
                temp_df = normalize_data(df[[col]], [col], positive)
                normalized_df[col] = temp_df[col]
    
    # 计算熵权
    valid_columns = [col for col in all_columns if col in normalized_df.columns]
    weights, entropy, diff_coef = entropy_weight(normalized_df, valid_columns)
    
    # 计算综合得分
    normalized_df['综合得分'] = calculate_comprehensive_score(normalized_df, valid_columns, weights)
    
    # 归一化得分到0-1
    min_score = normalized_df['综合得分'].min()
    max_score = normalized_df['综合得分'].max()
    if max_score == min_score:
        normalized_df['融合发展指数'] = 0.5
    else:
        normalized_df['融合发展指数'] = (normalized_df['综合得分'] - min_score) / (max_score - min_score) * 0.5 + 0.4
    
    # 填充NaN值
    normalized_df['融合发展指数'] = normalized_df['融合发展指数'].fillna(0.5)
    
    # 排名
    normalized_df['排名'] = normalized_df['融合发展指数'].rank(ascending=False, method='min').astype(int)
    
    # 计算各维度得分
    for cat_name, cat_info in indicators.items():
        cat_cols = [col for col in cat_info['columns'] if col in valid_columns]
        if cat_cols:
            cat_weights = {col: weights[col] for col in cat_cols}
            total_w = sum(cat_weights.values())
            cat_weights = {col: w/total_w for col, w in cat_weights.items()}
            normalized_df[f'{cat_name}得分'] = calculate_comprehensive_score(normalized_df, cat_cols, cat_weights)
    
    # 结果整理
    result_df = pd.DataFrame({
        '城市': df['城市'],
        '融合发展指数': normalized_df['融合发展指数'].round(4),
        '排名': normalized_df['排名'],
        '产业发展得分': normalized_df.get('产业发展得分', 0).round(4) if '产业发展得分' in normalized_df.columns else 0,
        '社会保障得分': normalized_df.get('社会保障得分', 0).round(4) if '社会保障得分' in normalized_df.columns else 0,
        '农业生产得分': normalized_df.get('农业生产得分', 0).round(4) if '农业生产得分' in normalized_df.columns else 0,
        '基础设施得分': normalized_df.get('基础设施得分', 0).round(4) if '基础设施得分' in normalized_df.columns else 0,
    })
    
    result_df = result_df.sort_values('排名')
    
    # 权重结果
    weight_df = pd.DataFrame({
        '指标': list(weights.keys()),
        '信息熵值': [round(entropy[col], 4) for col in weights.keys()],
        '差异系数': [round(diff_coef[col], 4) for col in weights.keys()],
        '权重': [round(weights[col], 4) for col in weights.keys()]
    })
    
    return result_df, weight_df, df


if __name__ == "__main__":
    result_df, weight_df, raw_df = run_entropy_analysis()
    
    print("=" * 60)
    print("熵权法权重计算结果")
    print("=" * 60)
    print(weight_df.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("九市融合发展水平测度结果")
    print("=" * 60)
    print(result_df.to_string(index=False))
