import os
import json
import subprocess
import time
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox

try:
    import pygetwindow as gw
    import pyautogui
except ImportError:
    messagebox.showerror("오류", "pygetwindow 또는 pyautogui 패키지가 설치되지 않았습니다. 터미널에서 설치해주세요.")

# UI 기본 테마 설정
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

CONFIG_FILE = "config.json"

class WorkspaceApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("연구 워크스페이스 세팅기 - Vibe Coding")
        self.geometry("620x580") # 창 크기 살짝 키움

        self.paths = self.load_config()

        # 상단 타이틀
        self.title_label = ctk.CTkLabel(self, text="🚀 원클릭 연구 워크스페이스", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=15)

        # 경로 리스트 스크롤 프레임
        self.list_frame = ctk.CTkScrollableFrame(self, width=500, height=200)
        self.list_frame.pack(pady=10)

        # 추가 버튼들
        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.pack(pady=10)

        self.add_file_btn = ctk.CTkButton(self.button_frame, text="프로그램(.exe) 추가", command=self.add_file)
        self.add_file_btn.grid(row=0, column=0, padx=10)

        self.add_folder_btn = ctk.CTkButton(self.button_frame, text="폴더 경로 추가", command=self.add_folder)
        self.add_folder_btn.grid(row=0, column=1, padx=10)

        # ✅ 2단계 추가 기능: 창 자동 정렬 옵션
        self.arrange_var = ctk.BooleanVar(value=True)
        self.arrange_checkbox = ctk.CTkCheckBox(self, text="실행 후 열려있는 창들을 화면에 자동 정렬하기", variable=self.arrange_var)
        self.arrange_checkbox.pack(pady=10)

        # 실행 버튼
        self.start_btn = ctk.CTkButton(self, text="🔥 연구 모드 시작", font=ctk.CTkFont(size=18, weight="bold"), height=50, fg_color="#2E7D32", hover_color="#1B5E20", command=self.start_workspace_thread)
        self.start_btn.pack(pady=15)

        # 상태 표시 라벨
        self.status_label = ctk.CTkLabel(self, text="대기 중...", text_color="gray")
        self.status_label.pack(pady=5)

        self.update_list()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_config(self):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.paths, f, ensure_ascii=False, indent=4)

    def add_file(self):
        filename = filedialog.askopenfilename(title="실행할 프로그램 선택", filetypes=[("Executables", "*.exe"), ("All Files", "*.*")])
        if filename and filename not in self.paths:
            self.paths.append(filename)
            self.save_config()
            self.update_list()

    def add_folder(self):
        foldername = filedialog.askdirectory(title="열어둘 폴더 선택")
        if foldername and foldername not in self.paths:
            self.paths.append(foldername)
            self.save_config()
            self.update_list()

    def remove_path(self, path):
        if path in self.paths:
            self.paths.remove(path)
            self.save_config()
            self.update_list()

    def update_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for path in self.paths:
            frame = ctk.CTkFrame(self.list_frame)
            frame.pack(fill="x", pady=5, padx=5)

            lbl = ctk.CTkLabel(frame, text=path, anchor="w", width=400)
            lbl.pack(side="left", padx=10)

            btn = ctk.CTkButton(frame, text="삭제", width=50, fg_color="#C62828", hover_color="#b71c1c", command=lambda p=path: self.remove_path(p))
            btn.pack(side="right", padx=10)

    # UI가 멈추지 않게 별도 스레드에서 실행
    def start_workspace_thread(self):
        if not self.paths:
            messagebox.showwarning("경고", "실행할 프로그램이나 폴더를 먼저 추가해주세요!")
            return
        
        self.status_label.configure(text="프로그램 실행 중...", text_color="orange")
        threading.Thread(target=self.run_and_arrange, daemon=True).start()

    def run_and_arrange(self):
        for path in self.paths:
            try:
                if os.path.isdir(path):
                    os.startfile(path)
                else:
                    subprocess.Popen(path)
            except Exception as e:
                print(f"실행 오류 ({path}): {e}")

        # 창이 뜨는 시간을 넉넉히 기다림
        self.status_label.configure(text="창이 뜨기를 기다리는 중 (3초)...", text_color="orange")
        time.sleep(3)

        if self.arrange_var.get():
            self.status_label.configure(text="창 자동 정렬 중...", text_color="orange")
            self.arrange_windows()

        self.status_label.configure(text="✅ 워크스페이스 세팅 완료!", text_color="green")

    def arrange_windows(self):
        try:
            screen_width, screen_height = pyautogui.size()
            windows = gw.getWindowsWithTitle('')
            
            valid_windows = [w for w in windows if w.title and w.width > 0 and w.height > 0 and w.isMinimized == False]
            target_windows = [w for w in valid_windows if "워크스페이스" not in w.title]

            # 등록된 개수만큼만 제어 (최대 4개)
            num_targets = min(len(target_windows), len(self.paths))
            targets = target_windows[:num_targets]

            if num_targets == 1:
                targets[0].maximize()
            
            elif num_targets == 2:
                targets[0].moveTo(0, 0)
                targets[0].resizeTo(screen_width // 2, screen_height)
                
                targets[1].moveTo(screen_width // 2, 0)
                targets[1].resizeTo(screen_width // 2, screen_height)
            
            elif num_targets == 3:
                # 왼쪽 1개 (전체 높이), 오른쪽 2개 (위/아래)
                targets[0].moveTo(0, 0)
                targets[0].resizeTo(screen_width // 2, screen_height)
                
                targets[1].moveTo(screen_width // 2, 0)
                targets[1].resizeTo(screen_width // 2, screen_height // 2)
                
                targets[2].moveTo(screen_width // 2, screen_height // 2)
                targets[2].resizeTo(screen_width // 2, screen_height // 2)

            elif num_targets >= 4:
                # 4등분 꽉 채우기
                targets[0].moveTo(0, 0)
                targets[0].resizeTo(screen_width // 2, screen_height // 2)
                
                targets[1].moveTo(screen_width // 2, 0)
                targets[1].resizeTo(screen_width // 2, screen_height // 2)
                
                targets[2].moveTo(0, screen_height // 2)
                targets[2].resizeTo(screen_width // 2, screen_height // 2)
                
                targets[3].moveTo(screen_width // 2, screen_height // 2)
                targets[3].resizeTo(screen_width // 2, screen_height // 2)
                
        except Exception as e:
            print(f"창 정렬 중 오류 발생: {e}")

if __name__ == "__main__":
    app = WorkspaceApp()
    app.mainloop()