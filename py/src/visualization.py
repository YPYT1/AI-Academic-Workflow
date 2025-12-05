"""可视化模块 - 生成论文所需图表"""
import zhplot  # 必须在matplotlib之前导入
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from config import FIGURE_DIR, COASTAL_CITIES, INLAND_CITIES
from data_loader import load_industry_structure_history, get_merged_city_data
from entropy_weight import run_entropy_analysis


def plot_industry_structure_trend():
    """
    图4-1: 福建省三次产业结构变化趋势图（折线图）
    """
    df = load_industry_structure_history()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(df['年份'], df['第一产业占比'], marker='o', markersize=4, linewidth=2, label='第一产业')
    ax.plot(df['年份'], df['第二产业占比'], marker='s', markersize=4, linewidth=2, label='第二产业')
    ax.plot(df['年份'], df['第三产业占比'], marker='^', markersize=4, linewidth=2, label='第三产业')
    
    ax.set_xlabel('年份', fontsize=12)
    ax.set_ylabel('占比（%）', fontsize=12)
    ax.legend(loc='best', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0, 60)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-1_福建省三次产业结构变化趋势图.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 已生成: 图4-1_福建省三次产业结构变化趋势图.png")


def plot_city_comparison_bar():
    """
    图4-2: 九个设区市融合发展指数对比图（柱状图）
    """
    result_df, _, _ = run_entropy_analysis()
    result_df = result_df.sort_values('融合发展指数', ascending=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#4CAF50' if city+'市' in [c.replace('市','')+'市' for c in COASTAL_CITIES] else '#FF9800' 
              for city in result_df['城市']]
    
    bars = ax.barh(result_df['城市'], result_df['融合发展指数'], color=colors, edgecolor='white', height=0.6)
    
    # 添加数值标签
    for bar, value in zip(bars, result_df['融合发展指数']):
        ax.text(value + 0.01, bar.get_y() + bar.get_height()/2, 
                f'{value:.3f}', va='center', fontsize=10)
    
    ax.set_xlabel('融合发展指数', fontsize=12)
    ax.set_xlim(0, 1.0)
    
    # 添加图例
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='#4CAF50', label='沿海城市'),
                       Patch(facecolor='#FF9800', label='内陆城市')]
    ax.legend(handles=legend_elements, loc='lower right', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-2_九个设区市融合发展指数对比图.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 已生成: 图4-2_九个设区市融合发展指数对比图.png")


def plot_radar_chart():
    """
    图4-3: 九个设区市各维度得分雷达图
    """
    result_df, _, _ = run_entropy_analysis()
    
    # 维度
    categories = ['产业发展', '社会保障', '农业生产', '基础设施']
    N = len(categories)
    
    # 角度
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))
    
    # 选择代表性城市：排名前3和后3
    top_cities = result_df.nsmallest(3, '排名')['城市'].tolist()
    bottom_cities = result_df.nlargest(3, '排名')['城市'].tolist()
    selected_cities = top_cities + bottom_cities
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(selected_cities)))
    
    for idx, city in enumerate(selected_cities):
        city_data = result_df[result_df['城市'] == city].iloc[0]
        values = [
            city_data['产业发展得分'],
            city_data['社会保障得分'],
            city_data['农业生产得分'],
            city_data['基础设施得分']
        ]
        values += values[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2, label=city, color=colors[idx])
        ax.fill(angles, values, alpha=0.1, color=colors[idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_ylim(0, 1)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0), fontsize=10)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-3_九个设区市各维度得分雷达图.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 已生成: 图4-3_九个设区市各维度得分雷达图.png")


def plot_coastal_inland_comparison():
    """
    图4-5: 沿海与内陆地区融合水平差异对比图（分组柱状图）
    """
    result_df, _, _ = run_entropy_analysis()
    
    # 计算沿海和内陆平均值
    coastal_cities_short = [c.replace('市', '') for c in COASTAL_CITIES]
    inland_cities_short = [c.replace('市', '') for c in INLAND_CITIES]
    
    coastal_data = result_df[result_df['城市'].isin(coastal_cities_short)]
    inland_data = result_df[result_df['城市'].isin(inland_cities_short)]
    
    dimensions = ['融合发展指数', '产业发展得分', '社会保障得分', '农业生产得分', '基础设施得分']
    coastal_means = [coastal_data[dim].mean() for dim in dimensions]
    inland_means = [inland_data[dim].mean() for dim in dimensions]
    
    x = np.arange(len(dimensions))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars1 = ax.bar(x - width/2, coastal_means, width, label='沿海地区', color='#4CAF50', edgecolor='white')
    bars2 = ax.bar(x + width/2, inland_means, width, label='内陆地区', color='#FF9800', edgecolor='white')
    
    # 添加数值标签
    for bar in bars1:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)
    for bar in bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)
    
    ax.set_ylabel('得分', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(['综合指数', '产业发展', '社会保障', '农业生产', '基础设施'], fontsize=11)
    ax.legend(fontsize=11)
    ax.set_ylim(0, 1.0)
    ax.grid(True, axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-5_沿海与内陆地区融合水平差异对比图.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 已生成: 图4-5_沿海与内陆地区融合水平差异对比图.png")


def generate_all_figures():
    """生成所有图表"""
    print("=" * 50)
    print("开始生成图表...")
    print("=" * 50)
    
    plot_industry_structure_trend()  # 图4-1
    plot_city_comparison_bar()       # 图4-2
    plot_radar_chart()               # 图4-3
    plot_coastal_inland_comparison() # 图4-5
    
    print("=" * 50)
    print(f"所有图表已保存至: {FIGURE_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    generate_all_figures()
