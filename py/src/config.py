"""配置文件"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"

# 图片输出目录
FIGURE_DIR = Path(__file__).parent.parent / "figer"

# 确保图片目录存在
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# 九个设区市
CITIES = ["福州市", "厦门市", "泉州市", "漳州市", "莆田市", "宁德市", "三明市", "南平市", "龙岩市"]

# 沿海城市
COASTAL_CITIES = ["福州市", "厦门市", "泉州市", "漳州市", "莆田市", "宁德市"]

# 内陆城市
INLAND_CITIES = ["三明市", "南平市", "龙岩市"]
