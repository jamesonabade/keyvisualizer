import tkinter as tk
from tkinter import messagebox, colorchooser, simpledialog
from pynput import keyboard
import configparser
import threading
import pystray
from PIL import Image, ImageDraw
import datetime
import os
import sys
import winreg
import time



class KeyVisualizer:

    # --- Funções de Configuração Visual ---
    def change_font_size(self, icon, item):
        self.root.after(0, self._prompt_font_size)

    def _prompt_font_size(self):
        current = int(self.config.get('Visual', 'font_size', fallback=15))
        new_size = simpledialog.askinteger("Tamanho da Fonte", "Digite o novo tamanho (ex: 15):", initialvalue=current, minvalue=8, maxvalue=72)
        if new_size:
            self.config.set('Visual', 'font_size', str(new_size))
            self.save_config()
            self.label.config(font=("Consolas", new_size, "bold"))

    def change_font_color(self, icon, item):
        self.root.after(0, self._prompt_font_color)

    def _prompt_font_color(self):
        current = self.config.get('Visual', 'font_color', fallback='#ffffff')
        color_code = colorchooser.askcolor(title="Escolha a Cor da Fonte", initialcolor=current)[1]
        if color_code:
            self.config.set('Visual', 'font_color', color_code)
            self.save_config()
            self.label.config(fg=color_code)

    def change_bg_color(self, icon, item):
        self.root.after(0, self._prompt_bg_color)

    def _prompt_bg_color(self):
        current = self.config.get('Visual', 'bg_color', fallback='#1e1e1e')
        color_code = colorchooser.askcolor(title="Escolha a Cor de Fundo", initialcolor=current)[1]
        if color_code:
            self.config.set('Visual', 'bg_color', color_code)
            self.save_config()
            self.root.config(bg=color_code)
            self.label.config(bg=color_code)

    def change_opacity(self, icon, item):
        self.root.after(0, self._prompt_opacity)

    def _prompt_opacity(self):
        current = float(self.config.get('Visual', 'opacity', fallback=0.8))
        new_op = simpledialog.askfloat("Opacidade", "Digite a opacidade (0.1 a 1.0):", initialvalue=current, minvalue=0.1, maxvalue=1.0)
        if new_op:
            self.config.set('Visual', 'opacity', str(new_op))
            self.save_config()
            self.root.attributes("-alpha", new_op)

    def change_duration(self, icon, item):
        self.root.after(0, self._prompt_duration)

    def _prompt_duration(self):
        current = int(self.config.get('Visual', 'display_duration', fallback=4000))
        new_dur = simpledialog.askinteger("Duração", "Tempo de exibição na tela (em milissegundos):", initialvalue=current, minvalue=500, maxvalue=10000)
        if new_dur:
            self.config.set('Visual', 'display_duration', str(new_dur))
            self.save_config()

    def __init__(self):
        self.config = configparser.ConfigParser()
        self.load_config()
        
        self.pressed_keys = {} # Agora é um dicionário para guardar o tempo
        self.current_log_text = ""
        self.log_file = "key_log.txt"
        
        # Variáveis de controle de exibição
        self.show_on_screen = self.config.getboolean('Comportamento', 'show_on_screen', fallback=True)
        self.position = self.config.get('Comportamento', 'position', fallback='bottom-right')
        self.start_with_windows = self.config.getboolean('Comportamento', 'start_with_windows', fallback=False)

        # Sincroniza o estado atual com o Registro do Windows
        self.sync_registry()

        # --- Configuração da Janela de Exibição (Tkinter) ---
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", float(self.config.get('Visual', 'opacity', fallback=0.8)))
        
        bg_color = self.config.get('Visual', 'bg_color', fallback='#1e1e1e')
        self.root.config(bg=bg_color)
        self.root.attributes("-transparentcolor", "grey")

        self.label = tk.Label(
            self.root, text="", 
            font=("Consolas", int(self.config.get('Visual', 'font_size', fallback=15)), "bold"),
            fg=self.config.get('Visual', 'font_color', fallback='#ffffff'),
            bg=bg_color,
            padx=20, pady=10
        )
        self.label.pack()
        self.root.withdraw()

        # --- Iniciar Listener de Teclado ---
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.listener.start()

        # --- Iniciar Ícone na Bandeja em Segundo Plano ---
        self.icon_thread = threading.Thread(target=self.run_tray, daemon=True)
        self.icon_thread.start()

    def load_config(self):
        if not os.path.exists('settings.ini'):
            with open('settings.ini', 'w') as f:
                f.write("[Visual]\nfont_size=15\nfont_color=white\nbg_color=#1e1e1e\nopacity=0.8\ndisplay_duration=4000\n\n"
                        "[Comportamento]\nshow_on_screen=True\nposition=bottom-right\nstart_with_windows=False\n")
        self.config.read('settings.ini')

    def save_config(self):
        if 'Comportamento' not in self.config.sections():
            self.config.add_section('Comportamento')
        self.config.set('Comportamento', 'show_on_screen', str(self.show_on_screen))
        self.config.set('Comportamento', 'position', self.position)
        self.config.set('Comportamento', 'start_with_windows', str(self.start_with_windows))
        
        with open('settings.ini', 'w') as configfile:
            self.config.write(configfile)

    def sync_registry(self):
        # Manipula o registro do Windows para autostart
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "KeyVisualizer_Jameson"
        exe_path = os.path.abspath(sys.argv[0]) 
        
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            if self.start_with_windows:
                # O comando adiciona aspas duplas para evitar problemas com espaços no caminho
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{exe_path}"')
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass # Se não existir a chave, ignora silenciosamente
            winreg.CloseKey(key)
        except Exception as e:
            print(f"Erro no registro: {e}")

    # --- Funções do Menu da Bandeja ---
    def toggle_visibility(self, icon, item):
        self.show_on_screen = not self.show_on_screen
        self.save_config()

    def toggle_autostart(self, icon, item):
        self.start_with_windows = not self.start_with_windows
        self.save_config()
        self.sync_registry()

    def show_about(self, icon, item):
        # Usamos self.root.after para garantir que a janela apareça na thread principal do Tkinter
        sobre_texto = "Key Visualizer\n\nCriado por: Jameson Abade dos Santos\n\nVersão: 2.0\nCaptura de teclas em tempo real com suporte a ABNT2."
        self.root.after(0, lambda: messagebox.showinfo("Sobre", sobre_texto))

    def set_position(self, pos):
        def handler(icon, item):
            self.position = pos
            self.save_config()
        return handler

    def create_tray_icon(self):
        try:
            # Verifica se está rodando como executável (PyInstaller) ou como script
            if hasattr(sys, '_MEIPASS'):
                icon_path = os.path.join(sys._MEIPASS, 'icon.ico')
            else:
                icon_path = 'icon.ico'
                
            return Image.open(icon_path)
        except Exception as e:
            # Fallback (Plano B): Se der algum erro ou não achar a imagem, desenha o quadrado azul
            print(f"Erro ao carregar ícone: {e}")
            img = Image.new('RGB', (64, 64), color=(30, 144, 255))
            d = ImageDraw.Draw(img)
            d.text((20, 10), "K", fill=(255, 255, 255), font_size=40)
            return img

    def run_tray(self):
        pos_menu = pystray.Menu(
            pystray.MenuItem('Centro Inferior', self.set_position('bottom-center'), checked=lambda item: self.position == 'bottom-center', radio=True),
            pystray.MenuItem('Canto Inferior Direito', self.set_position('bottom-right'), checked=lambda item: self.position == 'bottom-right', radio=True),
            pystray.MenuItem('Centro Superior', self.set_position('top-center'), checked=lambda item: self.position == 'top-center', radio=True),
            pystray.MenuItem('Canto Superior Esquerdo', self.set_position('top-left'), checked=lambda item: self.position == 'top-left', radio=True)
        )

        # Novo Submenu de Aparência
        visual_menu = pystray.Menu(
            pystray.MenuItem('Tamanho da Fonte', self.change_font_size),
            pystray.MenuItem('Cor da Fonte', self.change_font_color),
            pystray.MenuItem('Cor de Fundo', self.change_bg_color),
            pystray.MenuItem('Opacidade', self.change_opacity),
            pystray.MenuItem('Duração na Tela', self.change_duration)
        )

        menu = pystray.Menu(
            pystray.MenuItem('Exibir na Tela', self.toggle_visibility, checked=lambda item: self.show_on_screen),
            pystray.MenuItem('Posição da Tela', pos_menu),
            pystray.MenuItem('Aparência', visual_menu), # Adicionado aqui
            pystray.Menu.SEPARATOR,
            pystray.MenuItem('Iniciar com o Windows', self.toggle_autostart, checked=lambda item: self.start_with_windows),
            pystray.MenuItem('Sobre', self.show_about),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem('Sair', self.quit_app)
        )
        
        self.icon = pystray.Icon("KeyVis", self.create_tray_icon(), "KeyVisualizer", menu)
        self.icon.run()

    # --- Lógica de Captura e Processamento ---
    def get_key_name(self, key):
        if hasattr(key, 'name') and key.name:
            mapping = {
                'ctrl_l': 'CTRL', 'ctrl_r': 'CTRL', 'shift_l': 'SHIFT', 'shift_r': 'SHIFT', 
                'alt_l': 'ALT', 'alt_gr': 'ALT', 'cmd': 'WIN', 'cmd_r': 'WIN',
                'space': 'ESPAÇO', 'enter': 'ENTER', 'esc': 'ESC', 'tab': 'TAB', 
                'backspace': 'BACKSPACE', 'caps_lock': 'CAPS', 'delete': 'DEL',
                'up': '↑', 'down': '↓', 'left': '←', 'right': '→'
            }
            return mapping.get(key.name.lower(), key.name.upper())

        if hasattr(key, 'char') and key.char:
            char = key.char
            if len(char) == 1 and 1 <= ord(char) <= 26:
                return chr(ord(char) + 64)
            return char.upper()

        if hasattr(key, 'vk') and key.vk is not None:
            vk = key.vk
            if 65 <= vk <= 90: return chr(vk) 
            if 96 <= vk <= 105: return str(vk - 96) 
            abnt2_vks = {186: 'Ç', 191: ';', 192: "'", 193: '/', 219: '´', 220: ']', 221: '[', 222: '~', 226: '\\'}
            if vk in abnt2_vks: return abnt2_vks[vk]

        clean_name = str(key).replace('<', '').replace('>', '').replace('Key.', '')
        if clean_name.isdigit() and 65 <= int(clean_name) <= 90: return chr(int(clean_name))
        return clean_name.upper()

    def log_keystroke(self, text):
        if text == self.current_log_text:
            return
            
        self.current_log_text = text
        now = datetime.datetime.now()
        cutoff_time = now - datetime.timedelta(minutes=5)
        
        valid_lines = []
        
        # Lê o arquivo atual e filtra o que é mais velho que 5 minutos
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    for line in lines:
                        try:
                            # Tenta extrair a data e hora que está entre os colchetes [YYYY-MM-DD HH:MM:SS]
                            time_str = line[1:20]
                            log_time = datetime.datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
                            
                            # Só mantém a linha se ela for mais nova que o tempo de corte (5 min atrás)
                            if log_time >= cutoff_time:
                                valid_lines.append(line)
                        except (ValueError, IndexError):
                            # Ignora linhas que por acaso estejam corrompidas ou fora do padrão
                            pass
            except Exception as e:
                print(f"Erro ao ler o log: {e}")

        # Adiciona a nova tecla pressionada à lista
        timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
        valid_lines.append(f"[{timestamp_str}] {text}\n")
        
        # Sobrescreve o arquivo apenas com os últimos 5 minutos
        try:
            with open(self.log_file, "w", encoding="utf-8") as f:
                f.writelines(valid_lines)
        except Exception as e:
            print(f"Erro ao salvar o log: {e}")

    def update_display(self):
        if not self.pressed_keys:
            if hasattr(self, 'icon'):
                self.icon.title = "Aguardando teclas..."
            return
        
        mod_order = {'CTRL': 1, 'WIN': 2, 'ALT': 3, 'SHIFT': 4}
        # usar .keys() pois pressed_keys agora é um dicionário
        ordered_keys = sorted(list(self.pressed_keys.keys()), key=lambda x: (mod_order.get(x, 99), x))
        text = " + ".join(ordered_keys)
        
        if hasattr(self, 'icon'):
            self.icon.title = f"Pressionado: {text}"[:64]
        self.log_keystroke(text)

        if self.show_on_screen:
            self.label.config(text=text)
            self.root.update_idletasks()
            
            w = self.root.winfo_reqwidth()
            h = self.root.winfo_reqheight()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            
            if self.position == 'bottom-right': x, y = sw - w - 20, sh - h - 60
            elif self.position == 'top-center': x, y = (sw // 2) - (w // 2), 50
            elif self.position == 'top-left': x, y = 20, 50
            else: x, y = (sw // 2) - (w // 2), sh - h - 100
                
            self.root.geometry(f"{w}x{h}+{x}+{y}")
            self.root.deiconify()

            if hasattr(self, '_timer'):
                self.root.after_cancel(self._timer)
            
            duration = int(self.config.get('Visual', 'display_duration', fallback=4000))
            self._timer = self.root.after(duration, self.hide_display)
        else:
            self.hide_display()

    def hide_display(self):
        # Só esconde a tela se nenhuma tecla estiver sendo segurada
        if not self.pressed_keys:
            self.root.withdraw()

    def on_press(self, key):
        key_name = self.get_key_name(key)
        if key_name not in self.pressed_keys:
            # Salva o tempo exato em que a tecla foi pressionada
            self.pressed_keys[key_name] = time.time()
            self.update_display()

    def on_release(self, key):
        key_name = self.get_key_name(key)
        if key_name in self.pressed_keys:
            # Calcula quanto tempo ficou pressionada e remove do dicionário
            press_time = self.pressed_keys.pop(key_name)
            held_duration = time.time() - press_time
            
            # Registra no log a duração
            self.log_keystroke(f"[DURAÇÃO] Tecla {key_name} solta após {held_duration:.2f}s")
            
        if not self.pressed_keys:
            self.current_log_text = ""
            if hasattr(self, 'icon'):
                self.icon.title = "Aguardando teclas..."
            
            # Inicia o timer para esconder a UI apenas DEPOIS que todas as teclas foram soltas
            if hasattr(self, '_timer'):
                self.root.after_cancel(self._timer)
            duration = int(self.config.get('Visual', 'display_duration', fallback=4000))
            self._timer = self.root.after(duration, self.hide_display)

    def quit_app(self, icon, item):
        self.listener.stop()
        self.icon.stop()
        self.root.after(0, self.root.destroy)
        sys.exit()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = KeyVisualizer()
    app.run()