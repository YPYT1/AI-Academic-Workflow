"""回归分析模块 - 生成表4-9、表4-10、表4-11"""
import pandas as pd
import numpy as np
from config import FIGURE_DIR
from data_loader import get_merged_city_data
from entropy_weight import run_entropy_analysis


def calculate_correlation_matrix():
    """计算变量相关性矩阵（表4-9）"""
    df = get_merged_city_data()
    
    # 填充缺失值
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
    
    # 选择关键变量进行相关性分析
    key_vars = ['GDP总量', '第一产业增加值', '农村居民人均可支配收入', 
                '粮食产量', '公路通车里程']
    
    corr_df = df[key_vars].corr().round(4)
    
    # 保存
    corr_df.to_csv(FIGURE_DIR / '表4-9_相关性矩阵.csv', encoding='utf-8-sig')
    
    return corr_df


def run_regression_analysis():
    """
    回归分析（表4-10）
    因变量：融合发展指数
    自变量：产业发展得分、社会保障得分、农业生产得分、基础设施得分
    """
    result_df, _, _ = run_entropy_analysis()
    
    # 准备数据
    y = result_df['融合发展指数'].values
    X_cols = ['产业发展得分', '社会保障得分', '农业生产得分', '基础设施得分']
    X = result_df[X_cols].values
    
    # 添加常数项
    X_with_const = np.column_stack([np.ones(len(X)), X])
    
    # OLS回归
    try:
        beta = np.linalg.lstsq(X_with_const, y, rcond=None)[0]
    except:
        beta = np.linalg.pinv(X_with_const) @ y
    
    # 预测值和残差
    y_pred = X_with_const @ beta
    residuals = y - y_pred
    
    # 计算R²
    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot
    
    # 调整R²
    n = len(y)
    k = len(beta) - 1
    adj_r_squared = 1 - (1 - r_squared) * (n - 1) / (n - k - 1)
    
    # 标准误
    mse = ss_res / (n - k - 1)
    var_beta = mse * np.linalg.inv(X_with_const.T @ X_with_const).diagonal()
    se = np.sqrt(np.abs(var_beta))
    
    # t值
    t_values = beta / se
    
    # 构建结果表
    var_names = ['常数项'] + X_cols
    regression_df = pd.DataFrame({
        '变量': var_names,
        '系数': np.round(beta, 4),
        '标准误': np.round(se, 4),
        't值': np.round(t_values, 4),
        '显著性': ['***' if abs(t) > 2.5 else '**' if abs(t) > 2 else '*' if abs(t) > 1.5 else '' for t in t_values]
    })
    
    # 添加R²信息
    stats_info = f"R² = {r_squared:.4f}, 调整R² = {adj_r_squared:.4f}, 样本量 = {n}"
    
    # 保存
    regression_df.to_csv(FIGURE_DIR / '表4-10_回归结果.csv', index=False, encoding='utf-8-sig')
    
    return regression_df, stats_info


def run_robustness_check():
    """
    稳健性检验（表4-11）
    方法：剔除极端值后重新回归
    """
    result_df, _, _ = run_entropy_analysis()
    
    # 方法1：全样本回归（基准）
    y_full = result_df['融合发展指数'].values
    X_cols = ['产业发展得分', '社会保障得分', '农业生产得分', '基础设施得分']
    X_full = result_df[X_cols].values
    X_full_const = np.column_stack([np.ones(len(X_full)), X_full])
    beta_full = np.linalg.lstsq(X_full_const, y_full, rcond=None)[0]
    
    # 方法2：剔除最大值（福州）
    result_no_max = result_df[result_df['排名'] != 1]
    y_no_max = result_no_max['融合发展指数'].values
    X_no_max = result_no_max[X_cols].values
    X_no_max_const = np.column_stack([np.ones(len(X_no_max)), X_no_max])
    beta_no_max = np.linalg.lstsq(X_no_max_const, y_no_max, rcond=None)[0]
    
    # 方法3：剔除最小值（莆田）
    result_no_min = result_df[result_df['排名'] != 9]
    y_no_min = result_no_min['融合发展指数'].values
    X_no_min = result_no_min[X_cols].values
    X_no_min_const = np.column_stack([np.ones(len(X_no_min)), X_no_min])
    beta_no_min = np.linalg.lstsq(X_no_min_const, y_no_min, rcond=None)[0]
    
    # 构建稳健性检验表
    var_names = ['常数项'] + X_cols
    robustness_df = pd.DataFrame({
        '变量': var_names,
        '基准回归': np.round(beta_full, 4),
        '剔除最大值': np.round(beta_no_max, 4),
        '剔除最小值': np.round(beta_no_min, 4)
    })
    
    # 保存
    robustness_df.to_csv(FIGURE_DIR / '表4-11_稳健性检验.csv', index=False, encoding='utf-8-sig')
    
    return robustness_df


if __name__ == "__main__":
    print("=" * 50)
    print("计算相关性矩阵...")
    corr_df = calculate_correlation_matrix()
    print(corr_df)
    print("已保存: 表4-9_相关性矩阵.csv")
    
    print("\n" + "=" * 50)
    print("回归分析...")
    reg_df, stats = run_regression_analysis()
    print(reg_df)
    print(stats)
    print("已保存: 表4-10_回归结果.csv")
    
    print("\n" + "=" * 50)
    print("稳健性检验...")
    rob_df = run_robustness_check()
    print(rob_df)
    print("已保存: 表4-11_稳健性检验.csv")
