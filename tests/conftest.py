import sys
from pathlib import Path

# 프로젝트 루트(ALIVE_AI)를 sys.path에 추가
ROOT = Path(__file__).resolve().parents[1]

SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))