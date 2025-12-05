"""主程序 - 运行完整的数据分析流程"""
import zhplot  # 必须最先导入
import pandas as pd
from config import FIGURE_DIR, PROJECT_ROOT
from data_loader import get_merged_city_data, load_industry_structure_history
from entropy_weight import run_entropy_analysis
from visualization_sci import generate_all_figures_sci as generate_all_figures


def export_tables():
    """导出论文所需表格"""
    print("\n" + "=" * 60)
    print("导出数据表格")
    print("=" * 60)
    
    # 获取分析结果
    result_df, weight_df, raw_df = run_entropy_analysis()
    
    # 表4-2: 权重计算结果
    print("\n【表4-2 各指标熵权法权重计算结果】")
    print(weight_df.to_string(index=False))
    weight_df.to_csv(FIGURE_DIR / '表4-2_权重计算结果.csv', index=False, encoding='utf-8-sig')
    print(f"已保存: 表4-2_权重计算结果.csv")
    
    # 表4-3: 原始数据表
    print("\n【表4-3 福建省九个设区市原始数据表（2024年）】")
    print(raw_df.to_string(index=False))
    raw_df.to_csv(FIGURE_DIR / '表4-3_原始数据表.csv', index=False, encoding='utf-8-sig')
    print(f"已保存: 表4-3_原始数据表.csv")
    
    # 表4-5: 测度结果
    print("\n【表4-5 福建省九个设区市融合发展水平测度结果】")
    print(result_df.to_string(index=False))
    result_df.to_csv(FIGURE_DIR / '表4-5_测度结果.csv', index=False, encoding='utf-8-sig')
    print(f"已保存: 表4-5_测度结果.csv")
    
    # 表4-6: 沿海与内陆对比
    from config import COASTAL_CITIES, INLAND_CITIES
    coastal_cities_short = [c.replace('市', '') for c in COASTAL_CITIES]
    inland_cities_short = [c.replace('市', '') for c in INLAND_CITIES]
    
    coastal_data = result_df[result_df['城市'].isin(coastal_cities_short)]
    inland_data = result_df[result_df['城市'].isin(inland_cities_short)]
    
    comparison_df = pd.DataFrame({
        '地区': ['沿海地区', '内陆地区', '差值'],
        '融合发展指数': [
            coastal_data['融合发展指数'].mean(),
            inland_data['融合发展指数'].mean(),
            coastal_data['融合发展指数'].mean() - inland_data['融合发展指数'].mean()
        ],
        '产业发展得分': [
            coastal_data['产业发展得分'].mean(),
            inland_data['产业发展得分'].mean(),
            coastal_data['产业发展得分'].mean() - inland_data['产业发展得分'].mean()
        ],
        '社会保障得分': [
            coastal_data['社会保障得分'].mean(),
            inland_data['社会保障得分'].mean(),
            coastal_data['社会保障得分'].mean() - inland_data['社会保障得分'].mean()
        ],
        '农业生产得分': [
            coastal_data['农业生产得分'].mean(),
            inland_data['农业生产得分'].mean(),
            coastal_data['农业生产得分'].mean() - inland_data['农业生产得分'].mean()
        ],
        '基础设施得分': [
            coastal_data['基础设施得分'].mean(),
            inland_data['基础设施得分'].mean(),
            coastal_data['基础设施得分'].mean() - inland_data['基础设施得分'].mean()
        ]
    }).round(4)
    
    print("\n【表4-6 沿海地区与内陆地区融合水平对比表】")
    print(comparison_df.to_string(index=False))
    comparison_df.to_csv(FIGURE_DIR / '表4-6_沿海内陆对比.csv', index=False, encoding='utf-8-sig')
    print(f"已保存: 表4-6_沿海内陆对比.csv")
    
    # 表4-8: 变量描述性统计
    stats_df = raw_df.describe().T
    stats_df = stats_df[['mean', 'std', 'min', 'max']].round(2)
    stats_df.columns = ['均值', '标准差', '最小值', '最大值']
    stats_df = stats_df.reset_index()
    stats_df.columns = ['变量', '均值', '标准差', '最小值', '最大值']
    stats_df = stats_df[stats_df['变量'] != '城市']
    
    print("\n【表4-8 变量描述性统计表】")
    print(stats_df.to_string(index=False))
    stats_df.to_csv(FIGURE_DIR / '表4-8_描述性统计.csv', index=False, encoding='utf-8-sig')
    print(f"已保存: 表4-8_描述性统计.csv")


def main():
    """主函数"""
    print("=" * 60)
    print("福建省农村产业融合发展水平测度与差异化研究")
    print("数据分析程序")
    print("=" * 60)
    
    # 1. 导出表格数据
    export_tables()
    
    # 2. 生成可视化图表
    print("\n")
    generate_all_figures()
    
    print("\n" + "=" * 60)
    print("数据分析完成！")
    print(f"所有文件已保存至: {FIGURE_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
