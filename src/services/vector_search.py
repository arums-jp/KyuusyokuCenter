"""
ベクトル検索エンジン
"""
import json
import os
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class VectorSearchEngine:
    """ベクトル検索を実行するクラス"""
    
    def __init__(self, model_name: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2", 
                 cache_file: str = "./data/vector_cache.json"):
        self.model_name = model_name
        self.cache_file = cache_file
        self.model = None
        self.cache = {}
        self._load_cache()
    
    def _load_model(self):
        """モデルをロード（遅延ロード）"""
        if self.model is None:
            print(f"Loading model: {self.model_name}...")
            self.model = SentenceTransformer(self.model_name)
    
    def _load_cache(self):
        """キャッシュをロード"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
            except Exception as e:
                print(f"キャッシュ読み込みエラー: {e}")
                self.cache = {}
    
    def _save_cache(self):
        """キャッシュを保存"""
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"キャッシュ保存エラー: {e}")
    
    def encode(self, text: str):
        """テキストをベクトルに変換"""
        self._load_model()
        
        # キャッシュをチェック
        if text in self.cache:
            return np.array(self.cache[text])
        
        # 新規エンコード
        vector = self.model.encode(text, convert_to_numpy=True)
        self.cache[text] = vector.tolist()
        self._save_cache()
        
        return vector
    
    def search(self, query: str, documents: list, threshold: float = 0.6):
        """
        クエリに似たドキュメントを検索
        
        Args:
            query: 検索クエリ
            documents: 検索対象ドキュメントのリスト
            threshold: 類似度の閾値（0.0～1.0）
        
        Returns:
            [(score, document_index, document_text), ...] のリスト
        """
        if not documents:
            return []
        
        # クエリをエンコード
        query_vector = self.encode(query)
        
        # ドキュメントをエンコード
        doc_vectors = []
        for doc in documents:
            if isinstance(doc, dict):
                # レコード全体を結合してテキスト化
                text = ' '.join([str(v) for v in doc.values() if v])
            else:
                text = str(doc)
            
            vector = self.encode(text)
            doc_vectors.append(vector)
        
        # 類似度計算
        doc_vectors = np.array(doc_vectors)
        similarities = cosine_similarity([query_vector], doc_vectors)[0]
        
        # 閾値以上の結果をソート
        results = []
        for idx, score in enumerate(similarities):
            if score >= threshold:
                results.append((float(score), idx, documents[idx]))
        
        # スコア順でソート（降順）
        results.sort(key=lambda x: x[0], reverse=True)
        
        return results
    
    def clear_cache(self):
        """キャッシュをクリア"""
        self.cache = {}
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
        print("キャッシュをクリアしました")
