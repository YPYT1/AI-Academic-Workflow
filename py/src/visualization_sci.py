"""SCI论文级别可视化模块"""
import zhplot
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from config import FIGURE_DIR, COASTAL_CITIES, INLAND_CITIES
from data_loader import load_industry_structure_history
from entropy_weight import run_entropy_analysis

# SCI论文图表样式设置
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'axes.edgecolor': '#333333',
    'axes.linewidth': 1.2,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linestyle': '--',
    'grid.linewidth': 0.5,
    'xtick.direction': 'in',
    'ytick.direction': 'in',
    'xtick.major.size': 4,
    'ytick.major.size': 4,
    'legend.frameon': True,
    'legend.framealpha': 1,
    'legend.edgecolor': '#333333',
    'legend.fancybox': False,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.1,
})

# 配色方案（适合黑白打印）
COLORS = {
    'primary': '#2563EB',      # 蓝色
    'secondary': '#DC2626',    # 红色
    'tertiary': '#059669',     # 绿色
    'coastal': '#1E40AF',      # 深蓝（沿海）
    'inland': '#B45309',       # 棕色（内陆）
    'gray': '#6B7280',
}

# 线型（用于黑白打印区分）
LINE_STYLES = ['-', '--', '-.']
MARKERS = ['o', 's', '^', 'D', 'v', '<', '>', 'p', '*']


def plot_industry_structure_trend_sci():
    """图4-1: 福建省三次产业结构变化趋势图（SCI风格）"""
    df = load_industry_structure_history()
    
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # 绘制三条线，使用不同线型和标记
    ax.plot(df['年份'], df['第一产业占比'], 
            color=COLORS['primary'], linestyle='-', marker='o', 
            markersize=5, linewidth=1.8, markerfacecolor='white',
            markeredgewidth=1.5, label='第一产业')
    
    ax.plot(df['年份'], df['第二产业占比'], 
            color=COLORS['secondary'], linestyle='--', marker='s', 
            markersize=5, linewidth=1.8, markerfacecolor='white',
            markeredgewidth=1.5, label='第二产业')
    
    ax.plot(df['年份'], df['第三产业占比'], 
            color=COLORS['tertiary'], linestyle='-.', marker='^', 
            markersize=5, linewidth=1.8, markerfacecolor='white',
            markeredgewidth=1.5, label='第三产业')
    
    ax.set_xlabel('年份', fontsize=11, fontweight='bold')
    ax.set_ylabel('占比（%）', fontsize=11, fontweight='bold')
    ax.set_xlim(df['年份'].min()-1, df['年份'].max()+1)
    ax.set_ylim(0, 60)
    
    # 图例放在图内右上角
    ax.legend(loc='upper right', fontsize=10, ncol=1)
    
    # 添加主要年份的垂直参考线
    for year in [2010, 2015, 2020]:
        ax.axvline(x=year, color='#CCCCCC', linestyle=':', linewidth=0.8, alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-1_福建省三次产业结构变化趋势图.png')
    plt.close()
    print("✓ 已生成: 图4-1_福建省三次产业结构变化趋势图.png")


def plot_city_comparison_bar_sci():
    """图4-2: 九个设区市融合发展指数对比图（SCI风格水平柱状图）"""
    result_df, _, _ = run_entropy_analysis()
    result_df = result_df.sort_values('融合发展指数', ascending=True)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # 判断沿海/内陆
    coastal_short = [c.replace('市', '') for c in COASTAL_CITIES]
    colors = [COLORS['coastal'] if city in coastal_short else COLORS['inland'] 
              for city in result_df['城市']]
    
    # 绘制水平柱状图
    bars = ax.barh(result_df['城市'], result_df['融合发展指数'], 
                   color=colors, edgecolor='#333333', linewidth=0.8, height=0.65)
    
    # 添加数值标签
    for bar, value in zip(bars, result_df['融合发展指数']):
        ax.text(value + 0.015, bar.get_y() + bar.get_height()/2, 
                f'{value:.3f}', va='center', fontsize=9, fontweight='bold')
    
    ax.set_xlabel('融合发展指数', fontsize=11, fontweight='bold')
    ax.set_xlim(0, 1.05)
    ax.set_yticks(range(len(result_df)))
    ax.set_yticklabels(result_df['城市'], fontsize=10)
    
    # 添加网格线（仅x轴）
    ax.xaxis.grid(True, linestyle='--', alpha=0.4)
    ax.yaxis.grid(False)
    
    # 图例
    legend_elements = [
        mpatches.Patch(facecolor=COLORS['coastal'], edgecolor='#333333', label='沿海城市'),
        mpatches.Patch(facecolor=COLORS['inland'], edgecolor='#333333', label='内陆城市')
    ]
    ax.legend(handles=legend_elements, loc='lower right', fontsize=10)
    
    # 移除上边和右边框
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-2_九个设区市融合发展指数对比图.png')
    plt.close()
    print("✓ 已生成: 图4-2_九个设区市融合发展指数对比图.png")


def plot_radar_chart_sci():
    """图4-3: 九个设区市各维度得分雷达图（SCI风格）"""
    result_df, _, _ = run_entropy_analysis()
    
    categories = ['产业发展', '社会保障', '农业生产', '基础设施']
    N = len(categories)
    
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    
    # 选择代表性城市：前3和后3
    top_cities = result_df.nsmallest(3, '排名')['城市'].tolist()
    bottom_cities = result_df.nlargest(3, '排名')['城市'].tolist()
    selected_cities = top_cities + bottom_cities
    
    # 使用不同线型和标记区分
    line_styles = ['-', '-', '-', '--', '--', '--']
    markers = ['o', 's', '^', 'D', 'v', '<']
    colors = ['#1E40AF', '#059669', '#7C3AED', '#DC2626', '#B45309', '#6B7280']
    
    for idx, city in enumerate(selected_cities):
        city_data = result_df[result_df['城市'] == city].iloc[0]
        values = [
            city_data['产业发展得分'],
            city_data['社会保障得分'],
            city_data['农业生产得分'],
            city_data['基础设施得分']
        ]
        values += values[:1]
        
        ax.plot(angles, values, linestyle=line_styles[idx], marker=markers[idx],
                linewidth=1.8, markersize=6, label=city, color=colors[idx],
                markerfacecolor='white', markeredgewidth=1.5)
        ax.fill(angles, values, alpha=0.08, color=colors[idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
    ax.set_ylim(0, 1.1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9, color='#666666')
    
    # 图例放在右侧
    ax.legend(loc='upper left', bbox_to_anchor=(1.05, 1.0), fontsize=10,
              frameon=True, edgecolor='#333333')
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-3_九个设区市各维度得分雷达图.png')
    plt.close()
    print("✓ 已生成: 图4-3_九个设区市各维度得分雷达图.png")


def plot_coastal_inland_comparison_sci():
    """图4-5: 沿海与内陆地区融合水平差异对比图（SCI风格）"""
    result_df, _, _ = run_entropy_analysis()
    
    coastal_cities_short = [c.replace('市', '') for c in COASTAL_CITIES]
    inland_cities_short = [c.replace('市', '') for c in INLAND_CITIES]
    
    coastal_data = result_df[result_df['城市'].isin(coastal_cities_short)]
    inland_data = result_df[result_df['城市'].isin(inland_cities_short)]
    
    dimensions = ['融合发展指数', '产业发展得分', '社会保障得分', '农业生产得分', '基础设施得分']
    labels = ['综合指数', '产业发展', '社会保障', '农业生产', '基础设施']
    coastal_means = [coastal_data[dim].mean() for dim in dimensions]
    inland_means = [inland_data[dim].mean() for dim in dimensions]
    
    x = np.arange(len(labels))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(9, 5.5))
    
    # 使用填充图案区分（适合黑白打印）
    bars1 = ax.bar(x - width/2, coastal_means, width, label='沿海地区', 
                   color=COLORS['coastal'], edgecolor='#333333', linewidth=0.8)
    bars2 = ax.bar(x + width/2, inland_means, width, label='内陆地区', 
                   color=COLORS['inland'], edgecolor='#333333', linewidth=0.8,
                   hatch='///')
    
    # 添加数值标签
    for bar in bars1:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    for bar in bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    ax.set_ylabel('得分', fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10, fontweight='bold')
    ax.legend(fontsize=10, loc='upper right')
    ax.set_ylim(0, 0.85)
    
    # 添加水平参考线
    ax.axhline(y=0.5, color='#999999', linestyle=':', linewidth=1, alpha=0.7)
    
    # 移除上边和右边框
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / '图4-5_沿海与内陆地区融合水平差异对比图.png')
    plt.close()
    print("✓ 已生成: 图4-5_沿海与内陆地区融合水平差异对比图.png")


def generate_all_figures_sci():
    """生成所有SCI风格图表"""
    print("=" * 50)
    print("生成SCI论文风格图表...")
    print("=" * 50)
    
    plot_industry_structure_trend_sci()
    plot_city_comparison_bar_sci()
    plot_radar_chart_sci()
    plot_coastal_inland_comparison_sci()
    
    print("=" * 50)
    print(f"所有图表已保存至: {FIGURE_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    generate_all_figures_sci()
