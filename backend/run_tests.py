import sys
import os
import pytest

if __name__ == "__main__":
    backend_dir = os.path.abspath(os.path.dirname(__file__))
    tests_dir = os.path.join(backend_dir, "tests")
    os.environ["DATABASE_URL"] = "sqlite:///./test_jml.db"
    sys.path.insert(0, backend_dir)
    print(f"Iniciando ejecucion de pruebas en: {tests_dir}...")
    ret = pytest.main([
        tests_dir,
        "-v",
        "-p", "no:opik",
        "-p", "no:langsmith",
        "-p", "no:typeguard",
        "-p", "no:warnings"
    ])
    sys.exit(ret)
