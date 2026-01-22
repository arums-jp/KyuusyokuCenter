"""
設定管理モジュール
"""
import configparser
from pathlib import Path


class ConfigManager:
    """設定ファイルを管理するクラス"""
    
    def __init__(self, config_file: str = './config.ini'):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """設定ファイルをロード"""
        if Path(self.config_file).exists():
            self.config.read(self.config_file, encoding='utf-8')
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """デフォルト設定ファイルを作成"""
        self.config['App'] = {
            'title': '倉吉市給食センター食数管理システム',
            'version': '0.1.0',
            'theme': 'DarkBlue3',
        }
        self.config['Excel'] = {
            'data_file': './data/data.xlsx',
            'backup_folder': './backups',
        }
        self.config['VectorSearch'] = {
            'model': 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2',
            'similarity_threshold': '0.6',
            'enable_cache': 'true',
            'cache_file': './data/vector_cache.json',
        }
        self.config['UI'] = {
            'window_width': '1000',
            'window_height': '600',
            'font_family': 'MS Gothic',
            'font_size': '10',
        }
        self._save_config()
    
    def _save_config(self):
        """設定ファイルを保存"""
        Path(self.config_file).parent.mkdir(exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)
    
    def get(self, section: str, option: str, fallback=None):
        """設定値を取得"""
        try:
            return self.config.get(section, option)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def get_int(self, section: str, option: str, fallback=None):
        """設定値を整数で取得"""
        try:
            return self.config.getint(section, option)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def get_float(self, section: str, option: str, fallback=None):
        """設定値を浮動小数点数で取得"""
        try:
            return self.config.getfloat(section, option)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def get_boolean(self, section: str, option: str, fallback=None):
        """設定値をブール値で取得"""
        try:
            return self.config.getboolean(section, option)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def set(self, section: str, option: str, value: str):
        """設定値を更新して保存"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, option, str(value))
        self._save_config()

    def get_classifications_for_school(self, school_name: str) -> list:
        """
        学校に対応するクラス定義を取得
        
        Args:
            school_name: 学校名
        
        Returns:
            クラス名のリスト
        """
        # SpecialClassifications セクションで学校が定義されているか確認
        if self.config.has_section('SpecialClassifications'):
            if self.config.has_option('SpecialClassifications', school_name):
                value = self.config.get('SpecialClassifications', school_name)
                return [s.strip() for s in value.split(',') if s.strip()]
        
        # デフォルトのクラス定義を返す
        default_value = self.get('Classifications', 'default', '')
        if isinstance(default_value, str):
            return [s.strip() for s in default_value.split(',') if s.strip()]
        return []
