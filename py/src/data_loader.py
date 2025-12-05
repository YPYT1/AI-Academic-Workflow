"""数据加载和预处理模块"""
import pandas as pd
import numpy as np
from config import DATA_DIR, CITIES


def load_gdp_data():
    """加载九市GDP数据 (21-01.csv)"""
    file_path = DATA_DIR / "21_市县主要指标" / "21-01.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    # 提取九市数据
    data = []
    for city in CITIES:
        for idx, row in df.iterrows():
            if str(row[0]).strip() == city:
                data.append({
                    '城市': city.replace('市', ''),
                    'GDP总量': pd.to_numeric(row[2], errors='coerce'),
                    '第一产业增加值': pd.to_numeric(row[3], errors='coerce'),
                    '第二产业增加值': pd.to_numeric(row[4], errors='coerce'),
                    '第三产业增加值': pd.to_numeric(row[5], errors='coerce'),
                    '工业增加值': pd.to_numeric(row[6], errors='coerce'),
                    '人均GDP': pd.to_numeric(row[8], errors='coerce'),
                })
                break
    
    return pd.DataFrame(data)


def load_population_data():
    """加载九市人口数据 (21-04.csv)"""
    file_path = DATA_DIR / "21_市县主要指标" / "21-04.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    data = []
    for city in CITIES:
        for idx, row in df.iterrows():
            if str(row[0]).strip() == city:
                data.append({
                    '城市': city.replace('市', ''),
                    '常住人口': pd.to_numeric(row[2], errors='coerce'),
                    '城镇人口': pd.to_numeric(row[3], errors='coerce'),
                    '乡村人口': pd.to_numeric(row[4], errors='coerce'),
                })
                break
    
    return pd.DataFrame(data)


def load_income_data():
    """加载九市收入数据 (21-05.csv)"""
    file_path = DATA_DIR / "21_市县主要指标" / "21-05.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    data = []
    for city in CITIES:
        for idx, row in df.iterrows():
            if str(row[0]).strip() == city:
                # 第3列(index 2)是城镇居民收入数值
                # 第4列(index 3)是城镇增长率（跳过）
                # 第5列(index 4)是农村居民收入数值
                data.append({
                    '城市': city.replace('市', ''),
                    '城镇居民人均可支配收入': pd.to_numeric(row[2], errors='coerce'),
                    '农村居民人均可支配收入': pd.to_numeric(row[4], errors='coerce'),
                })
                break
    
    return pd.DataFrame(data)


def load_agriculture_data():
    """加载九市农产品产量数据 (21-09.csv)"""
    file_path = DATA_DIR / "21_市县主要指标" / "21-09.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    data = []
    for city in CITIES:
        for idx, row in df.iterrows():
            if str(row[0]).strip() == city:
                data.append({
                    '城市': city.replace('市', ''),
                    '粮食产量': pd.to_numeric(row[2], errors='coerce'),
                    '茶叶产量': pd.to_numeric(row[6], errors='coerce'),
                    '水果产量': pd.to_numeric(row[7], errors='coerce'),
                    '水产品产量': pd.to_numeric(row[9], errors='coerce'),
                })
                break
    
    return pd.DataFrame(data)


def load_road_data():
    """加载九市公路数据 (21-13.csv)"""
    file_path = DATA_DIR / "21_市县主要指标" / "21-13.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    data = []
    for city in CITIES:
        for idx, row in df.iterrows():
            if str(row[0]).strip() == city:
                data.append({
                    '城市': city.replace('市', ''),
                    '公路通车里程': pd.to_numeric(row[2], errors='coerce'),
                })
                break
    
    return pd.DataFrame(data)


def load_industry_structure_history():
    """加载福建省产业结构历史数据 (02-03.csv)"""
    file_path = DATA_DIR / "02_国民经济核算" / "02-03.csv"
    df = pd.read_csv(file_path, header=None, encoding='utf-8-sig')
    
    data = []
    for idx, row in df.iterrows():
        year = row[0]
        if str(year).isdigit() and int(year) >= 2000:
            data.append({
                '年份': int(year),
                '第一产业占比': pd.to_numeric(row[2], errors='coerce'),
                '第二产业占比': pd.to_numeric(row[3], errors='coerce'),
                '第三产业占比': pd.to_numeric(row[4], errors='coerce'),
            })
    
    return pd.DataFrame(data)


def get_merged_city_data():
    """合并所有九市数据"""
    gdp_df = load_gdp_data()
    pop_df = load_population_data()
    income_df = load_income_data()
    agri_df = load_agriculture_data()
    road_df = load_road_data()
    
    # 合并数据
    merged = gdp_df.merge(pop_df, on='城市', how='left')
    merged = merged.merge(income_df, on='城市', how='left')
    merged = merged.merge(agri_df, on='城市', how='left')
    merged = merged.merge(road_df, on='城市', how='left')
    
    return merged


if __name__ == "__main__":
    # 测试数据加载
    print("=" * 50)
    print("九市综合数据")
    print("=" * 50)
    df = get_merged_city_data()
    print(df.to_string())
    
    print("\n" + "=" * 50)
    print("产业结构历史数据")
    print("=" * 50)
    history_df = load_industry_structure_history()
    print(history_df.tail(10).to_string())
