"""
tkinter による UI 実装
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
from PIL import ImageGrab
from tkcalendar import Calendar
import io

class MainWindow:
    """メインウィンドウクラス"""
    
    def __init__(self, excel_store, vector_search, config):
        self.excel_store = excel_store
        self.vector_search = vector_search
        self.config = config

        # 設定から学校名と区分を読み込み
        self.schools = self._parse_config_list('Schools', 'schools')
        self.classifications = self._parse_config_list('Classifications', 'default')

        self.root = None
        self.clipboard_image_data = None
        self.selected_record_index = None

        # 学校選択状態を管理する辞書（学校名 -> True/False）
        self.school_selection = {}
        # 学校ボタンのリファレンスを保持する辞書（学校名 -> Button）
        self.school_buttons = {}

        # 区分選択状態を管理する辞書
        self.classification_selection = {}
        # 区分ボタンのリファレンス
        self.classification_buttons = {}
    
    def _parse_config_list(self, section: str, key: str):
        """config.ini からカンマ区切りリストを取得"""
        value = self.config.get(section, key, '')
        if isinstance(value, str):
            return [s.strip() for s in value.split(',') if s.strip()]
        return []
    
    def _get_school_groups(self):
        """学校をグループ分け（小学校、中学校、その他）"""
        elementary = [s for s in self.schools if s.endswith('小')]
        junior_high = [s for s in self.schools if s.endswith('中')]
        others = [s for s in self.schools if not s.endswith(('小', '中'))]
        return elementary, junior_high, others
    
    def _update_classifications_for_school(self, school_name: str):
        """学校に対応するクラス定義を取得"""
        return self.config.get_classifications_for_school(school_name)
    
    def show(self):
        """ウィンドウ表示"""
        self.root = tk.Tk()
        self.root.title('倉吉市給食センター食数管理システム')
        
        # 保存されたジオメトリを読み込み
        geometry = self.config.get('UI', 'geometry', '1000x700')
        self.root.geometry(geometry)
        
        # 終了時にジオメトリを保存
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # ノートブック（タブ）作成
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # タブ作成
        input_tab = ttk.Frame(notebook)
        search_tab = ttk.Frame(notebook)
        settings_tab = ttk.Frame(notebook)
        
        notebook.add(input_tab, text='新規記録')
        notebook.add(search_tab, text='検索')
        notebook.add(settings_tab, text='設定')
        
        # 各タブのレイアウト作成
        self._create_input_tab(input_tab)
        self._create_search_tab(search_tab)
        self._create_settings_tab(settings_tab)
        
        # ステータスバー
        self.status_var = tk.StringVar(value='')
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor=tk.W, fg='gray')
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.root.mainloop()
    
    def _create_input_tab(self, parent):
        """新規記録タブ作成"""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 日付
        ttk.Label(frame, text='日付:').grid(row=0, column=0, sticky=tk.W)
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        ttk.Entry(frame, textvariable=self.date_var, width=15).grid(row=0, column=1, padx=5, sticky=tk.W)
        ttk.Button(frame, text='📅 ピッカー', command=self._open_date_picker).grid(row=0, column=2, padx=5, sticky=tk.W)
        
        # 学校名
        ttk.Label(frame, text='学校名:').grid(row=1, column=0, sticky=tk.W)
        self.school_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.school_var, width=70).grid(row=1, column=1, columnspan=4, padx=5, sticky=tk.W)
        
        # 学校ボタン
        elementary, junior_high, others = self._get_school_groups()
        
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, columnspan=5, sticky='ew', pady=2)
        
        ttk.Label(btn_frame, text='小学校:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for school in elementary:
            btn = tk.Button(btn_frame, text=school, width=8, relief=tk.RAISED,
                           command=lambda s=school: self._toggle_school(s))
            btn.pack(side=tk.LEFT, padx=2)
            self.school_buttons[school] = btn
            self.school_selection[school] = False

        ttk.Button(btn_frame, text='【全小学校】', width=10,
                  command=lambda: self._select_all_schools(elementary)).pack(side=tk.LEFT, padx=5)

        btn_frame2 = ttk.Frame(frame)
        btn_frame2.grid(row=3, columnspan=5, sticky='ew', pady=2)

        ttk.Label(btn_frame2, text='中学校:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for school in junior_high:
            btn = tk.Button(btn_frame2, text=school, width=8, relief=tk.RAISED,
                           command=lambda s=school: self._toggle_school(s))
            btn.pack(side=tk.LEFT, padx=2)
            self.school_buttons[school] = btn
            self.school_selection[school] = False

        ttk.Button(btn_frame2, text='【全中学校】', width=10,
                  command=lambda: self._select_all_schools(junior_high)).pack(side=tk.LEFT, padx=5)

        btn_frame3 = ttk.Frame(frame)
        btn_frame3.grid(row=4, columnspan=5, sticky='ew', pady=2)

        ttk.Label(btn_frame3, text='その他:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for school in others:
            btn = tk.Button(btn_frame3, text=school, width=8, relief=tk.RAISED,
                           command=lambda s=school: self._toggle_school(s))
            btn.pack(side=tk.LEFT, padx=2)
            self.school_buttons[school] = btn
            self.school_selection[school] = False
        
        
        # 区分
        ttk.Label(frame, text='区分:').grid(row=5, column=0, sticky=tk.W)
        self.classification_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.classification_var, width=70).grid(row=5, column=1, columnspan=4, padx=5, sticky=tk.W)

        # 区分ボタン
        class_btn_frame = ttk.Frame(frame)
        class_btn_frame.grid(row=6, columnspan=5, sticky='ew', pady=2)

        # 学年
        grades = ['1年', '2年', '3年', '4年', '5年', '6年']
        ttk.Label(class_btn_frame, text='学年:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for g in grades:
            btn = tk.Button(class_btn_frame, text=g, width=4, relief=tk.RAISED,
                           command=lambda x=g: self._toggle_classification(x))
            btn.pack(side=tk.LEFT, padx=1)
            self.classification_buttons[g] = btn
            self.classification_selection[g] = False

        # 組
        class_btn_frame2 = ttk.Frame(frame)
        class_btn_frame2.grid(row=7, columnspan=5, sticky='ew', pady=2)
        groups = ['1組', '2組', '3組', 'A組', 'B組', 'C組']
        ttk.Label(class_btn_frame2, text='　組:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for g in groups:
            btn = tk.Button(class_btn_frame2, text=g, width=4, relief=tk.RAISED,
                           command=lambda x=g: self._toggle_classification(x))
            btn.pack(side=tk.LEFT, padx=1)
            self.classification_buttons[g] = btn
            self.classification_selection[g] = False

        # その他・教職員
        class_btn_frame3 = ttk.Frame(frame)
        class_btn_frame3.grid(row=8, columnspan=5, sticky='ew', pady=2)
        specials = ['教職員']
        ttk.Label(class_btn_frame3, text='その他:', font=('', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        for s in specials:
            btn = tk.Button(class_btn_frame3, text=s, width=8, relief=tk.RAISED,
                           command=lambda x=s: self._toggle_classification(x))
            btn.pack(side=tk.LEFT, padx=2)
            self.classification_buttons[s] = btn
            self.classification_selection[s] = False
        
        # 欠食理由
        ttk.Label(frame, text='欠食理由:').grid(row=9, column=0, sticky=tk.NW, pady=5)
        self.reason_text = tk.Text(frame, width=70, height=3)
        self.reason_text.grid(row=9, column=1, columnspan=4, padx=5, sticky=tk.W)
        
        # 人数
        ttk.Label(frame, text='児童人数:').grid(row=10, column=0, sticky=tk.W)
        self.student_count_var = tk.StringVar(value='0')
        ttk.Entry(frame, textvariable=self.student_count_var, width=15).grid(row=10, column=1, padx=5, sticky=tk.W)
        
        ttk.Label(frame, text='教職員人数:').grid(row=10, column=2, sticky=tk.W)
        self.staff_count_var = tk.StringVar(value='0')
        ttk.Entry(frame, textvariable=self.staff_count_var, width=15).grid(row=10, column=3, padx=5, sticky=tk.W)
        
        # メモと画像ボタン
        ttk.Label(frame, text='メモ:').grid(row=11, column=0, sticky=tk.NW, pady=5)
        self.memo_text = tk.Text(frame, width=50, height=2)
        self.memo_text.grid(row=11, column=1, columnspan=2, padx=5, sticky=tk.W)
        
        image_btn_frame = ttk.Frame(frame)
        image_btn_frame.grid(row=11, column=3, columnspan=2, sticky=tk.NW, pady=5)
        ttk.Button(image_btn_frame, text='クリップボード画像を貼り付け', 
                  command=self._paste_clipboard_image).pack(side=tk.TOP, padx=5, anchor=tk.W)
        self.image_status_var = tk.StringVar(value='')
        ttk.Label(image_btn_frame, textvariable=self.image_status_var, foreground='green').pack(side=tk.TOP, padx=5, anchor=tk.W)
        
        ttk.Separator(frame, orient=tk.HORIZONTAL).grid(row=12, columnspan=5, sticky='ew', pady=5)
        
        # ボタン
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=13, columnspan=5, sticky='ew')
        ttk.Button(button_frame, text='記録を保存', command=self._save_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text='クリア', command=self._clear_form).pack(side=tk.LEFT, padx=5)
    
    def _create_search_tab(self, parent):
        """検索タブ作成"""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 日付検索
        ttk.Label(frame, text='【日付で検索】', font=('', 10, 'bold')).pack(anchor=tk.W)
        ttk.Button(frame, text='📅 日付範囲を指定して検索', 
                  command=self._search_by_date).pack(anchor=tk.W, pady=5)
        
        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # キーワード検索
        ttk.Label(frame, text='【キーワード検索】', font=('', 10, 'bold')).pack(anchor=tk.W)
        search_frame = ttk.Frame(frame)
        search_frame.pack(fill=tk.X, pady=5)
        self.keyword_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.keyword_var, width=40).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text='検索', command=self._keyword_search).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # ベクトル検索
        ttk.Label(frame, text='【ベクトル検索（類義語検索）】', font=('', 10, 'bold')).pack(anchor=tk.W)
        vector_frame = ttk.Frame(frame)
        vector_frame.pack(fill=tk.X, pady=5)
        self.vector_var = tk.StringVar()
        ttk.Entry(vector_frame, textvariable=self.vector_var, width=40).pack(side=tk.LEFT, padx=5)
        ttk.Button(vector_frame, text='検索', command=self._vector_search).pack(side=tk.LEFT, padx=5)
        
        # 類似度スライダー
        threshold_frame = ttk.Frame(frame)
        threshold_frame.pack(fill=tk.X, pady=5)
        ttk.Label(threshold_frame, text='類似度閾値:').pack(side=tk.LEFT, padx=5)
        self.threshold_var = tk.DoubleVar(value=0.6)
        threshold_scale = ttk.Scale(threshold_frame, from_=0.0, to=1.0, 
                                   variable=self.threshold_var, orient=tk.HORIZONTAL)
        threshold_scale.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.threshold_display = ttk.Label(threshold_frame, text='0.60')
        self.threshold_display.pack(side=tk.LEFT, padx=5)
        threshold_scale.config(command=self._update_threshold_display)
        
        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # 検索結果
        ttk.Label(frame, text='【検索結果】', font=('', 10, 'bold')).pack(anchor=tk.W)
        self.search_results = tk.Text(frame, height=10, width=80)
        self.search_results.pack(fill=tk.BOTH, expand=True, pady=5)
        self.search_results.config(state=tk.DISABLED)
        
        # ボタン
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=5)
        ttk.Button(button_frame, text='すべてクリア', 
                  command=lambda: self._clear_search_results()).pack(side=tk.LEFT, padx=5)
    
    def _create_settings_tab(self, parent):
        """設定タブ作成"""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text='ベクトルキャッシュ管理:', font=('', 10, 'bold')).pack(anchor=tk.W, pady=5)
        ttk.Button(frame, text='キャッシュクリア', 
                  command=self._clear_cache).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(frame, text='情報:', font=('', 10, 'bold')).pack(anchor=tk.W, pady=5)
        ttk.Label(frame, text='バージョン: 0.3.0').pack(anchor=tk.W, padx=20)
        ttk.Label(frame, text='データファイル: ./data/data.xlsx').pack(anchor=tk.W, padx=20)
        ttk.Label(frame, text='ベクトル検索対応: ✓').pack(anchor=tk.W, padx=20)
        ttk.Label(frame, text='学校プリセット対応: ✓').pack(anchor=tk.W, padx=20)
    
    def _toggle_school(self, school_name: str):
        """学校をトグル（On/Off）"""
        # 選択状態を反転
        self.school_selection[school_name] = not self.school_selection[school_name]

        # ボタンの見た目を更新
        btn = self.school_buttons[school_name]
        if self.school_selection[school_name]:
            btn.config(relief=tk.SUNKEN, bg='lightblue')
        else:
            btn.config(relief=tk.RAISED, bg='SystemButtonFace')

        # 学校名フィールドを更新
        self._update_school_field()

        # 区分ボタンの状態を更新するなどの処理はここで行わない
        # 区分ボタンは学校の影響を受けない（ユーザーの要望通り）
        pass

        self._update_status(f'{"選択" if self.school_selection[school_name] else "選択解除"}: {school_name}')

    def _update_school_field(self):
        """選択された学校名をフィールドに反映"""
        selected_schools = [s for s, selected in self.school_selection.items() if selected]
        self.school_var.set('、'.join(selected_schools))
    
    def _select_all_schools(self, schools: list):
        """複数の学校をトグル（全選択/全解除）"""
        # 指定された学校がすべて選択されているかチェック
        all_selected = all(self.school_selection.get(school, False) for school in schools)

        # すべて選択されている場合は解除、そうでない場合は全選択
        new_state = not all_selected

        for school in schools:
            if school in self.school_selection:
                self.school_selection[school] = new_state
                btn = self.school_buttons[school]
                if new_state:
                    btn.config(relief=tk.SUNKEN, bg='lightblue')
                else:
                    btn.config(relief=tk.RAISED, bg='SystemButtonFace')

        # 学校名フィールドを更新
        self._update_school_field()

        # デフォルトのクラス定義を使用（本バージョンではボタン化したため何もしない）
        pass

        action = "選択" if new_state else "選択解除"
        self._update_status(f'{action}: {len(schools)}校')
    
    def _open_date_picker(self):
        """日付ピッカーを開く"""
        # カレンダーウィンドウを作成
        date_window = tk.Toplevel(self.root)
        date_window.title('日付を選択')
        date_window.geometry('350x400')
        
        # 現在の日付を初期値として使用
        try:
            current_date = datetime.strptime(self.date_var.get(), '%Y-%m-%d')
        except:
            current_date = datetime.now()
        
        # カレンダーウィジェットを作成
        cal = Calendar(date_window, selectmode='day',
                      year=current_date.year,
                      month=current_date.month,
                      day=current_date.day,
                      date_pattern='yyyy-mm-dd',
                      locale='ja_JP')
        cal.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        def set_date():
            selected_date = cal.get_date()
            self.date_var.set(selected_date)
            date_window.destroy()
            self._update_status(f'日付を更新しました: {selected_date}')
        
        ttk.Button(date_window, text='確定', command=set_date).pack(pady=10)
    
    def _save_record(self):
        """レコード保存"""
        try:
            date = self.date_var.get().strip()
            school = self.school_var.get().strip()
            classification = self.classification_var.get().strip()
            reason = self.reason_text.get('1.0', tk.END).strip()
            student_count = int(self.student_count_var.get() or 0)
            staff_count = int(self.staff_count_var.get() or 0)
            memo = self.memo_text.get('1.0', tk.END).strip()
            
            if not date or not school or not classification:
                messagebox.showerror('入力エラー', '日付、学校名、区分は必須です')
                return
            
            file_path = ''
            if self.clipboard_image_data:
                file_path = self._save_clipboard_image()
            
            self.excel_store.add_record(
                date=date,
                school=school,
                classification=classification,
                reason=reason,
                student_count=student_count,
                staff_count=staff_count,
                memo=memo,
                file_path=file_path
            )
            
            self._update_status(f'✓ レコード保存: {school} {classification}')
            self._clear_form()
            messagebox.showinfo('成功', 'レコードを保存しました')
        
        except ValueError as e:
            messagebox.showerror('数値入力エラー', str(e))
        except Exception as e:
            messagebox.showerror('エラー', str(e))
    
    def _clear_form(self):
        """フォームをクリア"""
        self.date_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.school_var.set('')
        self.classification_var.set('')
        self.reason_text.delete('1.0', tk.END)
        self.student_count_var.set('0')
        self.staff_count_var.set('0')
        self.memo_text.delete('1.0', tk.END)
        self.image_status_var.set('')
        self.clipboard_image_data = None

        # 学校の選択状態をリセット
        for school in self.school_selection:
            self.school_selection[school] = False
            if school in self.school_buttons:
                btn = self.school_buttons[school]
                btn.config(relief=tk.RAISED, bg='SystemButtonFace')

        # 区分の選択状態をリセット
        for x in self.classification_selection:
            self.classification_selection[x] = False
            if x in self.classification_buttons:
                btn = self.classification_buttons[x]
                btn.config(relief=tk.RAISED, bg='SystemButtonFace')
    
    def _paste_clipboard_image(self):
        """クリップボードから画像を貼り付け"""
        try:
            image = ImageGrab.grabclipboard()
            if image:
                self.clipboard_image_data = image
                self.image_status_var.set('✓ 画像が貼り付けられました')
                self._update_status('クリップボード画像が追加されました')
            else:
                messagebox.showerror('エラー', 'クリップボードに画像がありません')
        except Exception as e:
            messagebox.showerror('エラー', f'画像の貼り付けに失敗しました: {e}')
    
    def _save_clipboard_image(self):
        """クリップボード画像をファイルに保存"""
        if not self.clipboard_image_data:
            return ''
        
        try:
            assets_dir = Path('./assets')
            assets_dir.mkdir(exist_ok=True)
            
            filename = f"image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            file_path = assets_dir / filename
            
            self.clipboard_image_data.save(file_path)
            self.clipboard_image_data = None
            
            return str(file_path)
        
        except Exception as e:
            print(f'画像保存エラー: {e}')
            return ''
    
    def _search_by_date(self):
        """日付範囲で検索"""
        search_window = tk.Toplevel(self.root)
        search_window.title('日付範囲検索')
        search_window.geometry('800x450')
        
        today = datetime.now()
        
        # 開始日付カレンダー
        ttk.Label(search_window, text='開始日付を選択:', font=('', 10, 'bold')).pack(pady=5)
        cal_start = Calendar(search_window, selectmode='day',
                            year=today.year,
                            month=today.month,
                            day=today.day,
                            date_pattern='yyyy-mm-dd',
                            locale='ja_JP')
        cal_start.pack(padx=5, pady=5, side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 終了日付カレンダー
        ttk.Label(search_window, text='終了日付を選択:', font=('', 10, 'bold')).pack(pady=5)
        cal_end = Calendar(search_window, selectmode='day',
                          year=today.year,
                          month=today.month,
                          day=today.day,
                          date_pattern='yyyy-mm-dd',
                          locale='ja_JP')
        cal_end.pack(padx=5, pady=5, side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def execute_search():
            try:
                start_date = cal_start.get_date()
                end_date = cal_end.get_date()
                
                records = self.excel_store.get_all_records()
                filtered_records = []
                
                for idx, record in enumerate(records):
                    record_date = record.get('日付', '')
                    if start_date <= record_date <= end_date:
                        filtered_records.append((idx, record))
                
                self._display_search_results(filtered_records)
                self._update_status(f'日付範囲検索: {len(filtered_records)}件のレコードが見つかりました ({start_date} ～ {end_date})')
                search_window.destroy()
            except Exception as e:
                messagebox.showerror('エラー', str(e))
        
        button_frame = ttk.Frame(search_window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=10)
        ttk.Button(button_frame, text='検索', command=execute_search).pack(side=tk.LEFT, padx=5)
    
    def _keyword_search(self):
        """キーワード検索実行"""
        keyword = self.keyword_var.get().strip()
        if not keyword:
            messagebox.showwarning('入力エラー', '検索キーワードを入力してください')
            return
        
        results = self.excel_store.search_by_keyword(keyword)
        self._display_search_results(results)
        self._update_status(f'キーワード検索: {len(results)}件のレコードが見つかりました')
    
    def _vector_search(self):
        """ベクトル検索実行"""
        query = self.vector_var.get().strip()
        if not query:
            messagebox.showwarning('入力エラー', '検索クエリを入力してください')
            return
        
        threshold = self.threshold_var.get()
        
        records = self.excel_store.get_all_records()
        results = self.vector_search.search(query, records, threshold=threshold)
        
        self._display_vector_search_results(results)
        self._update_status(f'ベクトル検索: {len(results)}件のレコードが見つかりました')
    
    def _display_search_results(self, results):
        """検索結果を表示"""
        display_text = ''
        for idx, record in results:
            date = record.get('日付', '?')
            school = record.get('学校', '?')
            classification = record.get('区分', '?')
            reason = record.get('欠食理由', '?')
            students = record.get('児童人数', 0)
            staff = record.get('教職員人数', 0)
            
            display_text += f"[{idx}] {date} | {school} | {classification}\n"
            display_text += f"    理由: {reason}\n"
            display_text += f"    児童: {students}人, 教職員: {staff}人\n"
            display_text += '-' * 80 + '\n'
        
        self.search_results.config(state=tk.NORMAL)
        self.search_results.delete('1.0', tk.END)
        self.search_results.insert('1.0', display_text)
        self.search_results.config(state=tk.DISABLED)
    
    def _display_vector_search_results(self, results):
        """ベクトル検索結果を表示"""
        display_text = ''
        for score, idx, record in results:
            date = record.get('日付', '?')
            school = record.get('学校', '?')
            classification = record.get('区分', '?')
            reason = record.get('欠食理由', '?')
            
            display_text += f"[{idx}] (類似度: {score:.2%}) {date} | {school} | {classification}\n"
            display_text += f"    理由: {reason}\n"
            display_text += '-' * 80 + '\n'
        
        self.search_results.config(state=tk.NORMAL)
        self.search_results.delete('1.0', tk.END)
        self.search_results.insert('1.0', display_text)
        self.search_results.config(state=tk.DISABLED)
    
    def _clear_search_results(self):
        """検索結果をクリア"""
        self.search_results.config(state=tk.NORMAL)
        self.search_results.delete('1.0', tk.END)
        self.search_results.config(state=tk.DISABLED)
    
    def _update_threshold_display(self, value):
        """閾値表示を更新"""
        self.threshold_display.config(text=f'{float(value):.2f}')
    
    def _clear_cache(self):
        """キャッシュをクリア"""
        self.vector_search.clear_cache()
        self._update_status('ベクトルキャッシュをクリアしました')
        messagebox.showinfo('成功', 'キャッシュをクリアしました')
    
    def _toggle_classification(self, item_name: str):
        """区分をトグル（On/Off）"""
        # 選択状態を反転
        self.classification_selection[item_name] = not self.classification_selection[item_name]

        # ボタンの見た目を更新
        btn = self.classification_buttons[item_name]
        if self.classification_selection[item_name]:
            btn.config(relief=tk.SUNKEN, bg='lightgreen')
        else:
            btn.config(relief=tk.RAISED, bg='SystemButtonFace')

        # 区分フィールドを更新
        self._update_classification_field()
        self._update_status(f'{"区分選択" if self.classification_selection[item_name] else "区分解除"}: {item_name}')

    def _update_classification_field(self):
        """選択された区分をフィールドに反映"""
        selected_items = [x for x, selected in self.classification_selection.items() if selected]
        # 定義された順序（grades -> groups -> specials）で並べ替えるのが望ましいが、一旦選択順
        self.classification_var.set('、'.join(selected_items))

    def _update_status(self, message: str):
        """ステータスバー更新"""
        self.status_var.set(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def _on_closing(self):
        """ウィンドウを閉じる際の処理"""
        # 現在のジオメトリ（サイズと位置）を保存
        geometry = self.root.geometry()
        self.config.set('UI', 'geometry', geometry)
        self.root.destroy()
