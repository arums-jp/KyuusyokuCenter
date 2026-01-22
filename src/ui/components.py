"""
UI コンポーネント集
"""
import PySimpleGUI as sg
from datetime import datetime, timedelta
from typing import List, Callable


class CalendarPicker:
    """カレンダーピッカーコンポーネント"""
    
    @staticmethod
    def create_calendar_popup(initial_date: str = None) -> str:
        """
        カレンダーポップアップを表示して日付を返す
        
        Args:
            initial_date: 初期日付（YYYY-MM-DD 形式）
        
        Returns:
            選択された日付（YYYY-MM-DD 形式）、キャンセルされた場合は None
        """
        if initial_date:
            try:
                date_obj = datetime.strptime(initial_date, '%Y-%m-%d')
            except:
                date_obj = datetime.now()
        else:
            date_obj = datetime.now()
        
        month = date_obj.month
        year = date_obj.year
        
        while True:
            # カレンダー作成
            layout = CalendarPicker._create_calendar_layout(year, month, date_obj.day)
            
            window = sg.Window('日付を選択', layout, modal=True)
            
            event, values = window.read()
            
            if event == sg.WINDOW_CLOSED or event == 'キャンセル':
                window.close()
                return None
            
            elif event == '前月':
                window.close()
                month -= 1
                if month < 1:
                    month = 12
                    year -= 1
                date_obj = datetime(year, month, 1)
                continue
            
            elif event == '次月':
                window.close()
                month += 1
                if month > 12:
                    month = 1
                    year += 1
                date_obj = datetime(year, month, 1)
                continue
            
            elif isinstance(event, int):  # 日付ボタン
                window.close()
                selected_date = datetime(year, month, event).strftime('%Y-%m-%d')
                return selected_date
    
    @staticmethod
    def _create_calendar_layout(year: int, month: int, highlighted_day: int = None):
        """カレンダーレイアウトを作成"""
        import calendar
        
        layout = [
            [sg.Text(f'{year}年 {month}月', justification='center', size=(20, 1))],
            [sg.Button('前月', size=(6, 1)), sg.Button('次月', size=(6, 1))],
            [sg.Text('月'), sg.Text('火'), sg.Text('水'), sg.Text('木'), sg.Text('金'), sg.Text('土'), sg.Text('日')],
        ]
        
        cal = calendar.monthcalendar(year, month)
        
        for week in cal:
            row = []
            for day in week:
                if day == 0:
                    row.append(sg.Button('', size=(4, 2), disabled=True, disabled_button_color=('gray', 'gray')))
                else:
                    is_highlighted = day == highlighted_day
                    button_color = ('white', 'blue') if is_highlighted else ('black', 'white')
                    row.append(sg.Button(str(day), key=day, size=(4, 2), button_color=button_color))
            layout.append(row)
        
        layout.append([sg.Button('キャンセル', size=(20, 1))])
        
        return layout


class SchoolButtonGroup:
    """学校名プリセットボタングループ"""
    
    @staticmethod
    def create_school_buttons(schools: List[str], button_size: tuple = (12, 1)):
        """
        学校ボタングループを作成
        
        Args:
            schools: 学校名のリスト
            button_size: ボタンサイズ (幅, 高さ)
        
        Returns:
            PySimpleGUI レイアウト要素のリスト
        """
        layout = []
        
        # 小学校と中学校を分類
        elementary_schools = []
        junior_high_schools = []
        others = []
        
        for school in schools:
            if '小' in school:
                elementary_schools.append(school)
            elif '中' in school:
                junior_high_schools.append(school)
            else:
                others.append(school)
        
        # 【全小学校】【全中学校】ボタン
        layout.append([
            sg.Button('【全小学校】', key='select_all_elementary', size=(15, 1)),
            sg.Button('【全中学校】', key='select_all_junior_high', size=(15, 1)),
        ])
        layout.append([sg.Text('')])
        
        # 個別学校ボタン
        row = []
        for idx, school in enumerate(schools):
            if idx % 3 == 0 and idx > 0:
                layout.append(row)
                row = []
            
            row.append(sg.Button(school, key=f'school_{idx}', size=button_size))
        
        if row:
            layout.append(row)
        
        return layout
    
    @staticmethod
    def get_school_groups(schools: List[str]):
        """学校を小学校・中学校・その他に分類"""
        elementary_schools = []
        junior_high_schools = []
        others = []
        
        for school in schools:
            if '小' in school:
                elementary_schools.append(school)
            elif '中' in school:
                junior_high_schools.append(school)
            else:
                others.append(school)
        
        return elementary_schools, junior_high_schools, others


class DateRangePicker:
    """日付範囲ピッカー"""
    
    @staticmethod
    def create_date_range_popup(initial_start: str = None, initial_end: str = None):
        """
        日付範囲をピッカーで選択
        
        Returns:
            (start_date, end_date) タプル、キャンセルされた場合は (None, None)
        """
        if not initial_start:
            initial_start = datetime.now().strftime('%Y-%m-%d')
        if not initial_end:
            initial_end = datetime.now().strftime('%Y-%m-%d')
        
        layout = [
            [sg.Text('検索期間を指定してください', font=('MS Gothic', 11, 'bold'))],
            [sg.Text('開始日:'), sg.InputText(initial_start, key='start_date', size=(15, 1)), sg.Button('📅', key='start_picker')],
            [sg.Text('終了日:'), sg.InputText(initial_end, key='end_date', size=(15, 1)), sg.Button('📅', key='end_picker')],
            [sg.Button('検索', size=(10, 1)), sg.Button('キャンセル', size=(10, 1))],
        ]
        
        window = sg.Window('日付範囲を選択', layout, modal=True)
        
        while True:
            event, values = window.read()
            
            if event == sg.WINDOW_CLOSED or event == 'キャンセル':
                window.close()
                return None, None
            
            elif event == 'start_picker':
                selected = CalendarPicker.create_calendar_popup(values['start_date'])
                if selected:
                    window['start_date'].update(selected)
            
            elif event == 'end_picker':
                selected = CalendarPicker.create_calendar_popup(values['end_date'])
                if selected:
                    window['end_date'].update(selected)
            
            elif event == '検索':
                start = values['start_date'].strip()
                end = values['end_date'].strip()
                
                # 簡易バリデーション
                try:
                    datetime.strptime(start, '%Y-%m-%d')
                    datetime.strptime(end, '%Y-%m-%d')
                    window.close()
                    return start, end
                except ValueError:
                    sg.popup_error('日付形式が正しくありません (YYYY-MM-DD)')


class ClassificationCombo:
    """区分コンボボックス"""
    
    @staticmethod
    def create_combo_with_input(classifications: List[str], default_value: str = ''):
        """
        プリセット項目 + 直接入力が可能なコンボボックス
        
        Args:
            classifications: 区分のリスト
            default_value: デフォルト値
        
        Returns:
            PySimpleGUI Combo 要素
        """
        return sg.Combo(
            values=classifications,
            default_value=default_value,
            key='classification',
            size=(30, 1),
            editable=True,  # 直接入力可能
            readonly=False
        )
