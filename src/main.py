"""
メインアプリケーションエントリーポイント
"""
import sys
from pathlib import Path

# src ディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent))

from services.excel_store import ExcelDataStore
from services.vector_search import VectorSearchEngine
from ui.main_window import MainWindow
from utils.config import ConfigManager


def main():
    """アプリケーションを起動"""
    try:
        # 設定をロード
        config = ConfigManager('./config.ini')
        
        # Excel データストアを初期化
        data_file = config.get('Excel', 'data_file', './data/data.xlsx')
        excel_store = ExcelDataStore(data_file)
        print(f"[OK] Excel データストア初期化: {data_file}")

        # ベクトル検索エンジンを初期化
        model_name = config.get('VectorSearch', 'model')
        cache_file = config.get('VectorSearch', 'cache_file', './data/vector_cache.json')
        vector_search = VectorSearchEngine(model_name=model_name, cache_file=cache_file)
        print(f"[OK] ベクトル検索エンジン初期化")
        
        # UI を作成・表示
        window = MainWindow(excel_store, vector_search, config)
        window.show()
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
