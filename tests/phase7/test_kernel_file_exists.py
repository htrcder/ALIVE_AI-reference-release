from pathlib import Path

def test_kernel_file_exists():
    assert Path("src/phase7/kernel.py").exists()
