"""
Excel データストア管理モジュール
"""
import os
import json
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime


class ExcelDataStore:
    """Excel ファイルを操作するクラス"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Excel ファイルが存在しなければ作成"""
        if not os.path.exists(self.file_path):
            self._create_new_workbook()
    
    def _create_new_workbook(self):
        """新しいワークブックを作成"""
        wb = Workbook()
        
        # デフォルトシートを削除
        if 'Sheet' in wb.sheetnames:
            del wb['Sheet']
        
        # records シート作成
        ws_records = wb.create_sheet('records', 0)
        headers = ['日付', '学校', '区分', '欠食理由', '児童人数', '教職員人数', '合計', 'メモ', 'ファイルパス', '作成日時']
        ws_records.append(headers)
        
        # ヘッダーフォーマット
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True)
        for cell in ws_records[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # tags シート作成
        ws_tags = wb.create_sheet('tags', 1)
        ws_tags.append(['タグ名', '説明', '使用回数'])
        
        # metadata シート作成
        ws_metadata = wb.create_sheet('metadata', 2)
        ws_metadata.append(['レコードID', 'テキスト', 'ベクトル'])
        
        # 列幅を設定
        ws_records.column_dimensions['A'].width = 12
        ws_records.column_dimensions['B'].width = 15
        ws_records.column_dimensions['C'].width = 10
        ws_records.column_dimensions['D'].width = 20
        ws_records.column_dimensions['E'].width = 12
        ws_records.column_dimensions['F'].width = 12
        ws_records.column_dimensions['G'].width = 12
        ws_records.column_dimensions['H'].width = 25
        ws_records.column_dimensions['I'].width = 30
        ws_records.column_dimensions['J'].width = 20
        
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        wb.save(self.file_path)
    
    def add_record(self, date: str, school: str, classification: str, reason: str, 
                   student_count: int, staff_count: int, memo: str = '', file_path: str = ''):
        """新規レコード追加"""
        wb = load_workbook(self.file_path)
        ws = wb['records']
        
        total = student_count + staff_count
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        ws.append([date, school, classification, reason, student_count, staff_count, total, memo, file_path, created_at])
        wb.save(self.file_path)
        return ws.max_row - 1  # ヘッダーを除いたレコード番号
    
    def get_all_records(self):
        """すべてのレコード取得"""
        wb = load_workbook(self.file_path)
        ws = wb['records']
        
        records = []
        headers = [cell.value for cell in ws[1]]
        
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:  # 日付が存在するか確認
                record = dict(zip(headers, row))
                records.append(record)
        
        return records
    
    def update_record(self, row_num: int, **kwargs):
        """レコード更新"""
        wb = load_workbook(self.file_path)
        ws = wb['records']
        
        headers = [cell.value for cell in ws[1]]
        
        for col_idx, header in enumerate(headers, 1):
            if header in kwargs:
                ws.cell(row=row_num + 1, column=col_idx).value = kwargs[header]
        
        wb.save(self.file_path)
    
    def delete_record(self, row_num: int):
        """レコード削除"""
        wb = load_workbook(self.file_path)
        ws = wb['records']
        ws.delete_rows(row_num + 1, 1)
        wb.save(self.file_path)
    
    def search_by_keyword(self, keyword: str):
        """キーワード検索"""
        records = self.get_all_records()
        results = []
        
        for idx, record in enumerate(records):
            for value in record.values():
                if value and keyword in str(value):
                    results.append((idx, record))
                    break
        
        return results
