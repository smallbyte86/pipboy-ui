# ========================
# --- Standard Libraries ---
# ========================
import os
import time
import random
import webbrowser
import urllib.request
import urllib.parse
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
from PIL import ImageEnhance
import pygame

# ========================
# --- Configuration / Assets ---
# ========================
SCREEN_WIDTH = 1240
SCREEN_HEIGHT = 720
ASSETS_DIR = "assets"
SOUNDS_DIR = "sounds"

BOOT_IMAGE = os.path.join(ASSETS_DIR, "boot.jpg")
STANDBY_IMAGE = os.path.join(ASSETS_DIR, "standby.jpg")
PIPBOY_IMAGE = os.path.join(ASSETS_DIR, "3000.jpg")
VAULTTEC_IMAGE = os.path.join(ASSETS_DIR,"thumbsup.jpg")
FALLOUTBOY_GIF = os.path.join(ASSETS_DIR, "falloutboy.gif") # <-- Animated GIF path

BOOT_SOUND = os.path.join(SOUNDS_DIR, "falloutbootup.wav")
STANDBY_SOUND = os.path.join(SOUNDS_DIR, "standby.mp3")
CLICK_SOUND = os.path.join(SOUNDS_DIR, "click.mp3")
STATIC_SOUND = os.path.join(SOUNDS_DIR, "static.mp3")
VAULTTEC_SOUND = os.path.join(SOUNDS_DIR, "falloutbootup.wav")
QUACK_SOUND = os.path.join(SOUNDS_DIR, "quack.mp3")

STANDBY_DURATION = 2000 # ms
FADE_STEPS = 30
FADE_DELAY = 50 # ms
VAULTTEC_DURATION = 4000 # ms

# ========================
# --- Main App ---
# ========================
class PipBoyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pipboy-UI")
        self.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        self.configure(bg="black")
        self.resizable(False, False)

        pygame.mixer.init()

        self.container = tk.Frame(self, bg="black")
        self.container.pack(fill="both", expand=True)

        # Pages
        self.frames = {}
        for F in (BootPage, BootLogPage, StandbyPage, VaultTecPage, MainPage):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame(BootPage)

    def show_frame(self, page):
        frame = self.frames[page]
        frame.tkraise()
        if hasattr(frame, "start"):
            frame.start()


# -------------------------
# --- Boot Page ---
class BootPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="black")
        self.controller = controller
        self.skip = False

        # Load image or fallback text
        try:
            img = Image.open(BOOT_IMAGE).resize((600, 300))
            self.logo = ImageTk.PhotoImage(img)
            self.label = tk.Label(self, image=self.logo, bg="black")
        except:
            self.label = tk.Label(self, text="Welcome to Pip-Boy!", fg="#00ff00",
                                  bg="black", font=("Courier", 28))
        self.label.place(relx=0.5, rely=0.4, anchor="center")

        self.overlay = tk.Frame(self, bg="black")
        self.overlay.place(relwidth=1, relheight=1)

        self.boot_text = "...Initializing System..."
        self.displayed_text = ""
        self.current_char = 0
        self.cursor_visible = True
        self.text_label = tk.Label(self, text="", fg="#00ff00", bg="black", font=("Courier", 24))
        self.text_label.place(relx=0.5, rely=0.9, anchor="center")

        try:
            self.click_sound = pygame.mixer.Sound(CLICK_SOUND)
        except:
            self.click_sound = None

        
    def start(self):
        self.skip = False
        try:
            sound = pygame.mixer.Sound(STATIC_SOUND)
            self.channel = sound.play()
        except:
            self.channel = None

        self.fade_overlay(FADE_STEPS)

    def fade_overlay(self, step):
        if self.skip:
            self.overlay.place_forget()
            self.start_typing()
            return

        if step >= 0:
            alpha = int(255 * step / FADE_STEPS)
            color = f'#{alpha:02x}{alpha:02x}{alpha:02x}'
            self.overlay.config(bg=color)
            self.after(FADE_DELAY, lambda: self.fade_overlay(step-1))
        else:
            self.overlay.place_forget()
            self.start_typing()

    def start_typing(self):
        self.current_char = 0
        self.displayed_text = ""
        self.update_text()

    def update_text(self):
        if self.skip:
            self.finish_boot()
            return

        if self.current_char < len(self.boot_text):
            self.displayed_text += self.boot_text[self.current_char]
            self.current_char += 1
            self.text_label.config(text=self.displayed_text + "_")
            if self.click_sound:
                self.click_sound.play()
            self.after(80, self.update_text)
        else:
            self.blink_cursor()
            self.after(1000, self.finish_boot)

    def blink_cursor(self):
        if self.skip:
            return
        self.cursor_visible = not self.cursor_visible
        self.text_label.config(text=self.displayed_text + ("_" if self.cursor_visible else ""))
        self.after(500, self.blink_cursor)

    def skip_boot(self):
        self.skip = True
        if hasattr(self, 'channel') and self.channel:
            self.channel.stop()
        self.finish_boot()

    def finish_boot(self):
        self.controller.show_frame(BootLogPage)


# -------------------------
# --- Boot Log Page ---
class BootLogPage(tk.Frame):
    def __init__(self, parent,controller,speed_factor=1):
        super().__init__(parent, bg="black")
        self.controller = controller
        self.speed_factor = speed_factor

        self.boot_text = """Initializing system...
Detecting CPU... CPU0: AMD Ryzen 7 9800X3D ... OK
Checking RAM... Slot0: 32GB DDR5 ... OK
Checking RAM... Slot1: 32GB DDR5 ... OK
Loading BIOS extensions... OK
Initializing GPU... NVIDIA GeForce RTX 5070 ... OK
Detecting storage devices... Disk0: 512GB SSD ... OK
Detecting storage devices... Disk1: 1TB M.2 SSD ... OK
Loading drivers... USB drivers ... OK
Loading drivers... Audio drivers ... OK
Loading drivers... Network drivers ... OK
Initializing network interfaces... eth0 ... OK
Initializing network interfaces... wlan0 ... OK
Starting security modules... Firewall ... OK
Starting security modules... Anti-virus ... ERROR
Starting security modules... Secure boot ... OK
Checking peripherals... Keyboard ... OK
Checking peripherals... Mouse ... OK
Checking peripherals... Touchscreen ... OK
Checking peripherals... Display ... OK
Mounting file systems... C:\\ ... OK
Mounting file systems... D:\\ ... ERROR
Starting system services... Logging service ... OK
Starting system services... Update service ... OK
Starting system services... Time sync ... OK
Performing diagnostics... CPU test ... OK
Performing diagnostics... GPU test ... OK
Performing diagnostics... Memory test ... OK
Performing diagnostics... Disk integrity ... OK
Loading user interface modules... Pip-Boy core ... OK
Loading user interface modules... HUD overlay ... OK
Loading user interface modules... Input handling ... OK
Boot sequence complete.
Welcome to Pip-Boy 3000!
"""

        self.lines = self.boot_text.splitlines()
        self.current_line_index = 0
        self.current_word_index = 0

        self.font = ("Courier", 12)
        self.line_spacing = 20
        self.word_delay = 30
        self.cursor_blink_interval = 500
        self.flicker_chance = 0.05
        self.final_delay = 1000

        self.canvas = tk.Canvas(self, width=SCREEN_WIDTH, height=SCREEN_HEIGHT, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.start_x = 10
        self.start_y = 10
        self.current_x = self.start_x
        self.current_y = self.start_y

        try:
            self.click_sound = pygame.mixer.Sound(CLICK_SOUND)
        except:
            self.click_sound = None

        self.cursor_id = None
        self.cursor_visible = True

        
    def start(self):
        self.current_line_index = 0
        self.current_word_index = 0
        self.current_x = self.start_x
        self.current_y = self.start_y
        self.show_next_word()
        self.blink_cursor()
        self.flicker_screen()

    def show_next_word(self):
        if self.current_line_index >= len(self.lines):
            self.after(self.final_delay, self.finish_boot)
            return

        line = self.lines[self.current_line_index]
        words = line.split()

        if self.current_word_index >= len(words):
            self.current_line_index += 1
            self.current_word_index = 0
            self.current_x = self.start_x
            self.current_y += self.line_spacing
            self.after(int(self.word_delay / self.speed_factor), self.show_next_word)
            return

        word = words[self.current_word_index]
        color = "green" if word.upper() != "ERROR" else "red"

        word_id = self.canvas.create_text(self.current_x, self.current_y, anchor="nw",
                                          text=word, font=self.font, fill=color, tags="bootword")
        if random.random() < self.flicker_chance:
            self.after(20, lambda wid=word_id: self.flicker_word(wid))

        if self.click_sound:
            self.click_sound.play()

        temp_id = self.canvas.create_text(0, 0, text=word, font=self.font)
        bbox = self.canvas.bbox(temp_id)
        word_width = bbox[2] - bbox[0]
        self.canvas.delete(temp_id)
        self.current_x += word_width + 10

        self.current_word_index += 1
        self.after(int(self.word_delay / self.speed_factor), self.show_next_word)

    def flicker_word(self, word_id):
        current_color = self.canvas.itemcget(word_id, "fill")
        new_color = "black" if current_color != "black" else current_color
        self.canvas.itemconfigure(word_id, fill=new_color)
        self.after(50, lambda wid=word_id, orig=current_color: self.canvas.itemconfigure(wid, fill=orig))

    def flicker_screen(self):
        if random.random() < 0.03:
            self.canvas.configure(bg="#003300")
            self.after(30, lambda: self.canvas.configure(bg="black"))
        self.after(100, self.flicker_screen)

    def blink_cursor(self):
        if self.cursor_id:
            self.canvas.delete(self.cursor_id)
        if self.cursor_visible:
            self.cursor_id = self.canvas.create_text(self.current_x + 2, self.current_y, anchor="nw", text="_",
                                                     font=self.font, fill="green")
        self.cursor_visible = not self.cursor_visible
        self.after(self.cursor_blink_interval, self.blink_cursor)

    def skip_boot(self):
        if self.click_sound:
            self.click_sound.stop()
        self.finish_boot()

    def finish_boot(self):
        if self.cursor_id:
            self.canvas.delete(self.cursor_id)
        self.controller.show_frame(StandbyPage)


# -------------------------
# --- Standby Page ---
class StandbyPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#003300")
        self.controller = controller

        try:
            img = Image.open(STANDBY_IMAGE).resize((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.standby_img = ImageTk.PhotoImage(img)
            label = tk.Label(self, image=self.standby_img)
        except:
            label = tk.Label(self, text="Please Standby...", fg="green", bg="black", font=("Courier", 48))
        label.place(relwidth=1, relheight=1)
        
    def start(self):
        self.after(STANDBY_DURATION, self.goto_vaulttec)

    def goto_vaulttec(self):
        self.controller.show_frame(VaultTecPage)


# -------------------------
# --- Vault-Tec Splash Page ---
class VaultTecPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="black")
        self.controller = controller

        try:
            img = Image.open(VAULTTEC_IMAGE).resize((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.vault_img = ImageTk.PhotoImage(img)
            label = tk.Label(self, image=self.vault_img)
        except:
            label = tk.Label(self, text="Vault-Tec Approved!", fg="green", bg="black", font=("Courier", 48))
        label.place(relwidth=1, relheight=1)

    def start(self):
        try:
            sound = pygame.mixer.Sound(VAULTTEC_SOUND)
            sound.play()
        except: pass
        self.after(VAULTTEC_DURATION, lambda: self.controller.show_frame(MainPage))

#------------------------------
# ------Status Bars------------
class StatusBars(tk.Frame):
    def __init__(self, parent, fill_speed=200):
        super().__init__(parent, bg="black")
        self.fill_speed = fill_speed # Milliseconds between fill updates

        # HP bar
        self.hp_label = tk.Label(self, text="HP: 90/90", fg="green", bg="black", font=("Courier",12))
        self.hp_label.pack(side="left", padx=5)
        self.hp_bar = tk.Frame(self, bg="green", width=300, height=20)
        self.hp_bar.pack(side="left", padx=5)

        # Level bar (1.5x width of HP bar)
        self.level_label = tk.Label(self, text="Level: 1", fg="green", bg="black", font=("Courier",12))
        self.level_label.pack(side="left", padx=5)
        self.level_bar = tk.Frame(self, bg="green", width=600, height=20)
        self.level_bar.pack(side="left", padx=5)

        # AP bar
        self.ap_label = tk.Label(self, text="AP: 70/70", fg="green", bg="black", font=("Courier",12))
        self.ap_label.pack(side="left", padx=5)
        self.ap_bar = tk.Frame(self, bg="green", width=300, height=20)
        self.ap_bar.pack(side="left", padx=5)

        # For filling animation
        self.level = 1
        self.max_level = 100
        self.level_progress = 0
        self.after(self.fill_speed, self.fill_level_bar)

    def fill_level_bar(self):
        # Increment progress
        self.level_progress += 1
        if self.level_progress > 100:
            self.level_progress = 0
            self.level += 1
            if self.level > self.max_level:
                self.level = 1
            self.level_label.config(text=f"Level: {self.level}")

        # Update level bar width proportionally
        max_width = 225 # level bar width
        new_width = int(max_width * (self.level_progress / 0.75))
        self.level_bar.config(width=new_width)

        self.after(self.fill_speed, self.fill_level_bar)



class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="black")
        self.controller = controller

   # =========================
   # COLORS & FONTS
   # =========================
        self.green = "#00FF00"
        self.green_dim = "#00CC00"
        self.font_large = ("Courier", 32, "bold")
        self.font_medium = ("Courier", 20)
        self.font_small = ("Courier", 14)

    # =========================
    #     SOUND (pygame)
    # =========================
        self.click_sound = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.click_sound = pygame.mixer.Sound(os.path.join("sounds", "click.mp3"))
            self.click_sound.set_volume(0.4)
        except Exception as e:
            print("Click sound load error:", e)

    # =========================
    # EVIL DUCK / JIGSAW STATE
    # =========================
        self.evil_duck_active = False
        self.evil_duck_timer_id = None
        self.evil_duck_cooldown_ms = 5000 # 5 seconds, tweak as you like

        self.duck_select_count = 0

        self.jigsaw_triggered = False
        self.jigsaw_count = 0
        self.jigsaw_goal = 10 # total pieces, you already use (2,10) per item

    # =========================
    # SOUNDS (duck)
    # =========================
        try:
            self.duck_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "quack.mp3"))
            self.duck_sound.set_volume(0.5)
        except:
            self.duck_sound = None

        try:
            self.duck_evil_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "evil.mp3"))
            self.duck_evil_sound.set_volume(0.6)
        except:
            self.duck_evil_sound = None

    # ===========================
    # RADIO hijack sounds (optional but fun)
    # ===========================
        try:
            self.radio_static = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "static.mp3"))
            self.radio_static.set_volume(0.5)
        except:
            self.radio_static = None

        try:
            self.radio_hijack = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "static.mp3"))
            self.radio_hijack.set_volume(0.6)
        except:
            self.radio_hijack = None


        # =========================
        # TOP NAV BAR (2 underlines + band)
        # =========================
        self.nav_frame = tk.Frame(self, bg="black")
        self.nav_frame.pack(fill="x")

        self.top_underline = tk.Frame(self.nav_frame, bg=self.green, height=3)
        self.top_underline.pack(fill="x", side="top")

        self.button_band = tk.Frame(self.nav_frame, bg="black", height=38)
        self.button_band.pack(fill="x")
        self.button_band.pack_propagate(False)

        self.bottom_underline = tk.Frame(self.nav_frame, bg=self.green, height=3)
        self.bottom_underline.pack(fill="x", side="bottom")

        # Buttons
        self.nav_buttons = {}
        self.nav_labels = ["STAT", "INV", "DATA", "MAP", "RADIO"]

        for label in self.nav_labels:
            btn = tk.Label(
                self.button_band,
                text=label,
                fg=self.green,
                bg="black",
                font=self.font_medium,
                padx=14,
                pady=4
            )
            btn.pack(side="left", expand=True, fill="both")
            btn.bind("<Button-1>", lambda e, l=label: self.show_page(l))
            self.nav_buttons[label] = btn


    # ======================================
    #      BOTTOM STATUS BARS
    # ======================================
        self.init_bottom_bars()

        # Start animations
        self.after(500, self.animate_level_bar)
        self.after(3000, self.flicker)


        # =========================
        #       CENTER AREA
        # =========================
        self.center_frame = tk.Frame(self, bg="black")
        self.center_frame.pack(fill="both", expand=True)

        # ==================================
        #      Page container (covers center only)
        # ==================================
        self.page_container = tk.Frame(self.center_frame, bg="black")
        self.page_container.place(relwidth=1, relheight=1)

        # =========================
        #       CREATE PAGES
        # =========================
        self.pages = {}
        for name in self.nav_labels:
            frame = tk.Frame(self.page_container, bg="black")
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[name] = frame

        #for name, frame in self.pages.items():
            #frame.config(bg="red" if name == "INV" else "black") <------remove later is a debugging change to show if stack is working 

        # =========================
        #   PLACE ALL PAGES ONCE  <-----ensures every page frame exists and fills container 
        # =========================
        for frame in self.pages.values():
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # =========================
        #   BUILD PAGES
        # =========================

        self._build_stat_page(self.pages["STAT"])
        self._build_inv_page(self.pages["INV"])
        self._build_data_page(self.pages["DATA"])
        #self._build_map_page(self.pages["MAP"])
        #self._build_radio_page(self.pages["RADIO"])

    def _build_inv_page(self, inv):
        tk.Label(
            inv, 
            text="INVENTORY",
            fg=self.green,
            bg="black",
            font=self.font_medium
        ).place(relx=0.5, rely=0.08, anchor="center")


        tk.Label(
            inv,
            text="(placeholder)",
            fg=self.green_dim,
            bg="black",
            font=self.font_small
        ).place(relx=0.5, rely=0.18, anchor="center")

    def _build_data_page(self, data):
        tk.Label(
            data,
            text="DATA",
            fg=self.green,
            bg="black",
            font=self.font_medium
        ).place(relx=0.5, rely=0.08, anchor="center")


        tk.Label(
            data, 
            text="(placeholder)",
            fg=self.green_dim,
            bg="black",
            font=self.font_small
        ).place(relx=0.5, rely=0.18, anchor="center")





# =========================
#     BUILD INV PAGE
# =========================

    def _build_inv_page(self, inv):
        bg = tk.Frame(inv, bg="black")
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        bg.lower() 
      
        # ---- Keep INV-specific state on self---------
        if not hasattr(self, "inv_category"):
            self.inv_category = tk.StringVar(value="WEAP")
            self.inv_items_by_cat = self._inv_seed_data()
            self.inv_equipped = set() # item ids equipped
            self.inv_selected_index = 0


    # --- load INV icons once (greens them) ---
            print("EVIL ICON EXISTS?", os.path.exists("assets/icons/ducky_evil.png"))
        
            self.inv_icons = {
                "10mm": self.load_green_icon("assets/icons/10mm.png"),
                "knife": self.load_green_icon("assets/icons/knife.png"),
                "bat": self.load_green_icon("assets/icons/bat.png"),
                "vaultsuit": self.load_green_icon("assets/icons/vaultsuit.png"),
                "leather": self.load_green_icon("assets/icons/leather.png"),
                "stimpak": self.load_green_icon("assets/icons/stimpak.png"),
                "radaway": self.load_green_icon("assets/icons/radaway.png"),
                "bobby": self.load_green_icon("assets/icons/bobby.png"),
                "holotape": self.load_green_icon("assets/icons/holotape.png"),
                "duct": self.load_green_icon("assets/icons/duct.png"),
                "screw": self.load_green_icon("assets/icons/screw.png"),
                "fishingrod": self.load_green_icon("assets/icons/fishingrod.png"),
                "molotov": self.load_green_icon("assets/icons/molotov.png"),
                "net": self.load_green_icon("assets/icons/net.png"),
                "binoculars": self.load_green_icon("assets/icons/binoculars.png"),
                "flashlight": self.load_green_icon("assets/icons/flashlight.png"),
                "ak47": self.load_green_icon("assets/icons/ak47.png"),
                "brass": self.load_green_icon("assets/icons/brass.png"),
                "can": self.load_green_icon("assets/icons/can.png"),
                "card101": self.load_green_icon("assets/icons/card101.png"),
                "compass": self.load_green_icon("assets/icons/compass.png"),
                "ducky": self.load_green_icon("assets/icons/ducky.png"),
                "crown": self.load_green_icon("assets/icons/crown.png"),
                "crowbar": self.load_green_icon("assets/icons/crowbar.png"),
                "compass": self.load_green_icon("assets/icons/compass.png"),
                "cog": self.load_green_icon("assets/icons/cog.png"),
                "tea": self.load_green_icon("assets/icons/tea.png"),
                "coat": self.load_green_icon("assets/icons/coat.png"),
                "gasmask": self.load_green_icon("assets/icons/gasmask.png"),
                "geiger": self.load_green_icon("assets/icons/geiger.png"),
                "glove": self.load_green_icon("assets/icons/glove.png"),
                "goggles": self.load_green_icon("assets/icons/goggles.png"),
                "heavy ammo": self.load_green_icon("assets/icons/heavy ammo.png"),
                "holy water": self.load_green_icon("assets/icons/holy water.png"),
                "lee": self.load_green_icon("assets/icons/lee.png"),
                "lighter": self.load_green_icon("assets/icons/lighter.png"),
                "lockpicks": self.load_green_icon("assets/icons/lockpicks.png"),
                "med": self.load_green_icon("assets/icons/med.png"),
                "money": self.load_green_icon("assets/icons/money.png"),
                "comic": self.load_green_icon("assets/icons/comic.png"),
                "photo": self.load_green_icon("assets/icons/photo.png"),
                "radpotion": self.load_green_icon("assets/icons/radpotion.png"),
                "circuit": self.load_green_icon("assets/icons/circuit.png"),
                "rope": self.load_green_icon("assets/icons/rope.png"),
                "shotgun": self.load_green_icon("assets/icons/shotgun.png"),
                "shotgun ammo": self.load_green_icon("assets/icons/shotgun ammo.png"),
                "slingshot": self.load_green_icon("assets/icons/slingshot.png"),
                "soda": self.load_green_icon("assets/icons/soda.png"),
                "spear": self.load_green_icon("assets/icons/spear.png"),
                "rifle": self.load_green_icon("assets/icons/rifle.png"),
                "tire iron": self.load_green_icon("assets/icons/tire iron.png"),
                "map": self.load_green_icon("assets/icons/map.png"),
                "whistle": self.load_green_icon("assets/icons/whistle.png"),
                "vial": self.load_green_icon("assets/icons/vial.png"),
                "geiger": self.load_green_icon("assets/icons/geiger.png"),
                "glass": self.load_green_icon("assets/icons/glass.png"),
                "spring": self.load_green_icon("assets/icons/spring.png"),
                "jigsaw": self.load_green_icon("assets/icons/jigsaw.png"),
                "ducky_evil": self.load_green_icon("assets/icons/ducky_evil.png"),
            }


    # --- Header ---
        tk.Label(
            inv,
            text="INVENTORY",
            fg=self.green,
            bg="black",
            font=self.font_medium
        ).place(relx=0.5, rely=0.06, anchor="center")

    # --- Category bar ---
        cat_frame = tk.Frame(inv, bg="black")
        cat_frame.place(relx=0.5, rely=0.14, anchor="n")

        self.inv_cat_buttons = {}
        categories = ["WEAP", "APPAREL", "AID", "MISC", "JUNK"]
        for c in categories:
            b = tk.Label(
                cat_frame,
                text=c,
                fg=self.green,
                bg="black",
                font=self.font_small,
                padx=12,
                pady=2
            )
            b.pack(side="left", padx=6)
            b.bind("<Button-1>", lambda e, cat=c: self._inv_set_category(cat))
            self.inv_cat_buttons[c] = b

    # underline for category bar
        underline = tk.Frame(inv, bg=self.green, height=2)
        underline.place(relx=0.1, rely=0.20, relwidth=0.8)

    # --- Main layout: list (left) + details (right) ---
        body = tk.Frame(inv, bg="black")
        body.place(relx=0.5, rely=0.23, anchor="n", relwidth=0.90, relheight=0.62)

    # Left: list
        left = tk.Frame(body, bg="black")
        left.place(relx=0.0, rely=0.0, relwidth=0.55, relheight=1.0)

        self.inv_list = tk.Listbox(
            left,
            bg="black",
            fg=self.green,
            selectbackground=self.green,
            selectforeground="black",
            activestyle="none",
            highlightthickness=1,
            highlightbackground=self.green,
            relief="flat",
            font=self.font_small
        )
        self.inv_list.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
        self.inv_list.bind("<<ListboxSelect>>", self._inv_on_select)

    # Right: details panel
        right = tk.Frame(body, bg="black", highlightthickness=1, highlightbackground=self.green)
        right.place(relx=0.58, rely=0.0, relwidth=0.42, relheight=1.0)

        # ===== RIGHT SIDE ICON (DETAILS) ======
        self.inv_detail_icon = tk.Label(right, bg="black")
        self.inv_detail_icon.place(relx=0.94, rely=0.08,anchor="ne")


# ====== DETAILS LIST ======================  

        self.inv_detail_title = tk.Label(right, text="", fg=self.green, bg="black", font=self.font_medium)
        self.inv_detail_title.place(relx=0.06, rely=0.08, anchor="w")

        self.inv_detail_line1 = tk.Label(right, text="", fg=self.green, bg="black", font=self.font_small)
        self.inv_detail_line1.place(relx=0.06, rely=0.22, anchor="w")

        self.inv_detail_line2 = tk.Label(right, text="", fg=self.green, bg="black", font=self.font_small)
        self.inv_detail_line2.place(relx=0.06, rely=0.30, anchor="w")

        self.inv_detail_line3 = tk.Label(right, text="", fg=self.green, bg="black", font=self.font_small)
        self.inv_detail_line3.place(relx=0.06, rely=0.38, anchor="w")

        self.inv_detail_equipped = tk.Label(right, text="", fg=self.green_dim, bg="black", font=self.font_small)
        self.inv_detail_equipped.place(relx=0.06, rely=0.50, anchor="w")

        self.inv_detail_line3 = tk.Label(right, text="", fg=self.green, bg="black", font=self.font_small)
        self.inv_detail_line3.place(relx=0.06, rely=0.92, anchor="w") # progress item text
        

        #help_txt = "↑/↓ select Enter equip/unequip"
        #tk.Label(right, text=help_txt, fg=self.green_dim, bg="black", font=self.font_small)\
            #.place(relx=0.06, rely=0.92, anchor="w")

    # --- Keyboard navigation (bind on the INV frame so it works when INV shown) ---
        #inv.bind("<Up>", lambda e: self._inv_move(-1))
        #inv.bind("<Down>", lambda e: self._inv_move(1))
        #inv.bind("<Return>", lambda e: self._inv_toggle_equip())
        

    # Initial draw
        self._inv_refresh_category_buttons()
        self._inv_refresh_list(select_index=0)

    # =========================
    # ICON: WHITE -> GREEN
    # =========================
    def load_green_icon(self, path, size=(250, 250)):
        img = Image.open(path).convert("RGBA").resize(size, Image.LANCZOS)

        r, g, b, a = img.split()

        # Use original brightness as green intensity
        green_img = Image.merge(
            "RGBA",
            (
                Image.new("L", img.size, 0),
                r, # reuse red channel as brightness
                Image.new("L", img.size, 0),
                a
            )
        )

        return ImageTk.PhotoImage(green_img, master=self)


    # =========================
    # INV SEED DATA
    # =========================

    def _inv_seed_data(self):
    # You can replace this later with real data.
        return {
            "WEAP": [
                {"id": "10mm", "name": "10mm Pistol", "stat": "DMG 18", "weight": 3.5, "value": 45},
                {"id": "ak47", "name": "AK47", "stat": "DMG 22", "weight": 8.2, "value": 32},  
                {"id": "lee", "name": "Pipe Rifle", "stat": "DMG 20", "weight": 9.0, "value": 32},
                {"id": "rifle", "name": "Winchester", "stat": "DMG 35", "weight": 8.7, "value": 35},
                {"id": "spear", "name": "Spear", "stat": "DMG 18", "weight": 6.4, "value": 18},
                {"id": "brass", "name": "Brass Knuckles", "stat": "DMG 8", "weight": 0.4, "value": 5},
                {"id": "crowbar", "name": "Crowbar", "stat": "DMG 16", "weight": 1.2, "value": 5},
                {"id": "tire iron", "name": "Tire Iron", "stat": "DMG 12", "weight": 1.1, "value": 5},
                {"id": "slingshot", "name": "Slingshot", "stat": "DMG 12", "weight": 0.3, "value": 1},
                {"id": "knife", "name": "Combat Knife", "stat": "DMG 12", "weight": 1.0, "value": 20}, 
                {"id": "bat", "name": "Baseball Bat", "stat": "DMG 27", "weight": 4.0, "value": 15},

            ],


            "APPAREL": [
                {"id": "vaultsuit", "name": "Vault Suit", "stat": "DR 5", "weight": 1.0, "value": 34},
                {"id": "leather", "name": "Leather Armor", "stat": "DR 15", "weight": 8.0, "value": 65},
                {"id": "coat", "name": "Leather Jacket", "stat": "DR 17", "weight": 6.0, "value": 85},
                {"id": "gasmask", "name": "Gas Mask", "stat": "Rad Resist", "weight": 2.0, "value": 52},
                {"id": "glove", "name": "Fingerless Gloves", "stat": "DR 7", "weight": 0.8, "value": 25},
                {"id": "goggles", "name": "Goggles", "stat": "DR 15", "weight": 1.3, "value": 25},
            ],

            "AID": [
                {"id": "stimpak", "name": "Stimpak", "stat": "HEAL +30", "weight": 0.1, "value": 60},
                {"id": "radaway", "name": "RadAway", "stat": "RAD -300", "weight": 0.1, "value": 45},
                {"id": "holy water", "name": "Purified Water", "stat": "HEAL +10", "weight": 0.3, "value": 35},
                {"id": "vial", "name": "Irradiated Water", "stat": "HEAL+5 RAD +5", "weight": 0.5, "value": 45},
                {"id": "can", "name": "Tuna", "stat": "HEAL +8", "weight": 0.2, "value": 30},
                {"id": "med", "name": "Med-X", "stat": "DMG Resist", "weight": 0.1, "value": 50},
            ],

            "MISC": [
                {"id": "bobby", "name": "Bobby Pin", "stat": "LOCKPICK", "weight": 0.0, "value": 1},
                {"id": "holotape", "name": "Holotape", "stat": "AUDIO DATA", "weight": 0.0, "value": 10},
                {"id": "fishingrod", "name": "Fishing Rod", "stat": "Tool", "weight": 2.2, "value": 15},
                {"id": "flashlight", "name": "Flashlight", "stat": "TOOL", "weight": 2.2, "value": 15},
                {"id": "compass", "name": "Compass", "stat": "TOOL", "weight": 0.0, "value": 1},
                {"id": "lighter", "name": "Lighter", "stat": "TOOL", "weight": 0.1, "value": 1}, 
                {"id": "map", "name": "Map Fragment", "stat": "TOOL", "weight": 0.0, "value": 1},
                {"id": "money", "name": "Pre-War Money", "stat": "TOOL", "weight": 0.0, "value": 0},
                {"id": "photo", "name": "Camera", "stat": "TOOL", "weight": 0.7, "value": 1},  
                {"id": "geiger", "name": "Geiger Counter", "stat": "TOOL", "weight": 0.0, "value": 1},        
            ],

            "JUNK": [
                {"id": "duct", "name": "Duct Tape", "stat": "COMPONENT", "weight": 0.5, "value": 8},
                {"id": "screw", "name": "Screw", "stat": "COMPONENT", "weight": 0.0, "value": 2},
                {"id": "soda", "name": "Nuka Cola", "stat": "COMPONENT"},
                {"id": "circuit", "name": "Circuit", "stat": "COMPONENT", "weight": 0.0, "value": 1},
                {"id": "cog", "name": "Gears", "stat": "COMPONENT", "weight": 0.7, "value": 1},
                {"id": "spring", "name": "Spring", "stat": "COMPONENT", "weight": 0.5, "value": 1},
                {"id": "glass", "name": "Cracked Glass", "stat": "COMPONENT"},                
                {"id": "ducky", "name": "Rubber Ducky", "stat": "COLLECTIBLE"},
                {"id": "card101", "name": "Vault 101 ID Card", "stat": "COMPONENT"},
                {"id": "crown", "name": "Lucky Coin", "stat": "COLLECTIBLE"},
                {"id": "comic", "name": "Comic Book", "stat": "COMPONENT", "weight": 0.0, "value": 1},
                {"id": "glass", "name": "Cracked Glass", "stat": "COMPONENT"},
                {"id": "jigsaw", "name": "Puzzle Piece", "stat": "COLLECTIBLE", "progress":(2,10)},
            ],
        }


    # =========================
    # INV INTERACTION
    # =========================
    def _inv_set_category(self, cat):
        self.inv_category.set(cat)
        self.inv_selected_index = 0
        self._inv_refresh_category_buttons()
        self._inv_refresh_list(select_index=0)
        self._play_click()


    def _inv_refresh_category_buttons(self):
        active = self.inv_category.get()
        for c, b in self.inv_cat_buttons.items():
            if c == active:
                b.config(bg=self.green, fg="black")
            else:
                b.config(bg="black", fg=self.green)


    def _inv_refresh_list(self, select_index=0):
        cat = self.inv_category.get()
        items = self.inv_items_by_cat.get(cat, [])

        self.inv_list.delete(0, "end")
        for it in items:
            equipped_mark = " *" if it["id"] in self.inv_equipped else ""
            self.inv_list.insert("end", f"{it['name']}{equipped_mark}")

        if items:
            select_index = max(0, min(select_index, len(items) - 1))
            self.inv_list.selection_clear(0, "end")
            self.inv_list.selection_set(select_index)
            self.inv_list.activate(select_index)
            self.inv_list.see(select_index)
            self.inv_selected_index = select_index
            self._inv_show_details(items[select_index])
        else:
            self.inv_detail_title.config(text="(empty)")
            self.inv_detail_line1.config(text="")
            self.inv_detail_line2.config(text="")
            self.inv_detail_line3.config(text="")
            self.inv_detail_equipped.config(text="")


    def _inv_on_select(self, event=None):
        sel = self.inv_list.curselection()
        if not sel:
            return
        idx = int(sel[0])
        self.inv_selected_index = idx
        items = self.inv_items_by_cat.get(self.inv_category.get(), [])
        if 0 <= idx < len(items):
            self._inv_show_details(items[idx])


    def _inv_show_details(self, item):
        self.inv_current_item = item
        self.inv_detail_title.config(text=item.get("name", ""))
        self.inv_detail_line1.config(text=item.get("stat", ""))

        if "progress" in item:
            cur, total = item["progress"]
            self.inv_detail_line2.config(text=f"Pieces Found: {cur}/{total}")
            self.inv_detail_line3.config(text="A fragment of something larger…")
        else:
            wt = item.get("weight")
            val = item.get("value")

            self.inv_detail_line2.config(text=f"WT {wt}" if wt is not None else "")
            self.inv_detail_line3.config(text=f"VAL {val}" if val is not None else "")

        self.inv_detail_equipped.config(
            text="EQUIPPED" if item.get("id") in self.inv_equipped else ""
        )
  
# ==============================
# Rubber Duck Easter Egg
# ==============================
        if item.get("id") == "ducky":
            self.inv_detail_line2.config(text="") # hide WT line for duck

    # Count duck selections (ONLY for duck)
            self.duck_select_count += 1

    # Every 10th selection -> EVIL DUCK
            if self.duck_select_count >= 5:
                self.duck_select_count = 0
                self._activate_evil_duck_mode()

                self.inv_detail_line3.config(text="It knows what you did.")

                evil_icon = self.inv_icons.get("ducky_evil")
                if evil_icon:
                    self.inv_detail_icon.config(image=evil_icon)
                    self.inv_detail_icon.image = evil_icon # keep ref

                try:
                    self.duck_evil_sound.stop()
                    self.duck_evil_sound.play()
                except:
                    pass

            else:
                duck_lines = [
                    "It stares back at you.",
                    "You feel judged.",
                    "This is important, probably.",
                    "Quack.",
                    "…it knows."
                ]
                self.inv_detail_line3.config(text=random.choice(duck_lines))

                normal_icon = self.inv_icons.get("ducky")
                if normal_icon:
                    self.inv_detail_icon.config(image=normal_icon)
                    self.inv_detail_icon.image = normal_icon # keep ref

                if random.random() < 0.7:
                    try:
                        self.duck_sound.stop()
                        self.duck_sound.play()
                    except:
                        pass

            return # <-- CRITICAL: stop later code overwriting the icon


        # --- show icon on the right ---

        
        icon = getattr(self, "inv_icons", {}).get(item["id"])
        if icon:
            self.inv_detail_icon.config(image=icon)
            self.inv_detail_icon.image = icon # keep reference
        else:
            self.inv_detail_icon.config(image="")
            self.inv_detail_icon.image = None


    # =========================
    # EVIL DUCK COOLDOWN 
    # =========================

    def _activate_evil_duck_mode(self):

        if getattr(self, "evil_duck_timer_id", None):
            try:
                self.after_cancel(self.evil_duck_timer_id)
            except:
                pass
            self.evil_duck_timer_id = None

        self.evil_duck_active = True  
        print("EVIL DUCK ON")  

        # start cooldown timer
        self.evil_duck_timer_id = self.after(
            self.evil_duck_cooldown_ms,         
            self._deactivate_evil_duck_mode
        )

        # Optional: play static/hijack sound once
        self._play_sound(getattr(self, "radio_static", None))
        self._play_sound(getattr(self, "duck_evil_sound", None))

    def _deactivate_evil_duck_mode(self):
        """Turn evil duck OFF and restore normal details/icon."""
        self.evil_duck_active = False
        self.evil_duck_timer_id = None
        print("EVIL DUCK OFF")

        # Restore whatever is currently selected in INV
        try:
            item = getattr(self, "inv_current_item", None)
            if item:
                # Re-render details normally (this will also restore normal duck icon)
                self._inv_show_details(item)
        except Exception as e:
            print("Restore after evil duck failed:", e)

    # =============================
    #        END OF DUCKS
    # ==============================

    def _inv_move(self, delta):
        items = self.inv_items_by_cat.get(self.inv_category.get(), [])
        if not items:
            return
        new_idx = self.inv_selected_index + delta
        new_idx = max(0, min(new_idx, len(items) - 1))
        self._inv_refresh_list(select_index=new_idx)
        self._play_click()


    def _inv_toggle_equip(self):
        items = self.inv_items_by_cat.get(self.inv_category.get(), [])
        if not items:
            return
        item = items[self.inv_selected_index]
        item_id = item["id"]

        if item_id in self.inv_equipped:
            self.inv_equipped.remove(item_id)
        else:
            self.inv_equipped.add(item_id)

    # refresh list line to show/remove the *
        self._inv_refresh_list(select_index=self.inv_selected_index)
        self._play_click()


    def _play_click(self):
        # Safe: only plays if you already created self.click_sound via pygame
        try:
            if getattr(self, "click_sound", None):
                self.click_sound.stop()
                self.click_sound.play()


        except:
            pass


# ==========================================
#         BUILD DATA PAGE
# ==========================================  
    def _build_data_page(self, data):
        # --- (A) Solid background layer (guarantees full black coverage) ---
        bg = tk.Frame(data, bg="black")
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        bg.lower()

        # --- (B) Header (same vibe as INV) ---
        header = tk.Frame(data, bg="black")
        header.place(relx=0.5, rely=0.06, anchor="center")

        tk.Label(
            header,
            text="DATA",
            fg=self.green,
            bg="black",
            font=self.font_medium
        ).pack()

        # underline under header (optional but matches your style)
        underline = tk.Frame(data, bg=self.green, height=2)
        underline.place(relx=0.1, rely=0.12, relwidth=0.8)

        # --- Body container (consistent margins like INV) ---
        body = tk.Frame(data, bg="black")
        body.place(relx=0.5, rely=0.16, anchor="n", relwidth=0.90, relheight=0.76)

        # Left panel list container (like INV list area)
        left = tk.Frame(body, bg="black", highlightthickness=1, highlightbackground=self.green)
        left.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)

        sections = ["QUESTS", "WORKSHOPS", "STATS", "SETTINGS"]

        # store rows for selection/highlight
        self.data_rows = []
        self.data_selected_index = 0

        # build rows
        for i, name in enumerate(sections):
            row = tk.Frame(left, bg="black")
            row.pack(fill="x", pady=6, padx=10)

            lbl = tk.Label(
                row,
                text=name,
                fg=self.green,
                bg="black",
                font=self.font_small
            )
            lbl.pack(side="left")

            # click selects (MUST be inside loop)
            row.bind("<Button-1>", lambda e, idx=i: self._data_select(idx))
            lbl.bind("<Button-1>", lambda e, idx=i: self._data_select(idx))

            self.data_rows.append((row, lbl))

        # selector line (sits under the selected row)
        self.data_selector = tk.Frame(left, bg=self.green, height=2)
        self.data_selector.place(x=0, y=0, relwidth=1)

        # set initial selection after geometry exists
        self.after(10, lambda: self._data_select(0))


    def _data_select(self, idx):
        self.data_selected_index = idx

        # reset all rows
        for row, lbl in self.data_rows:
            row.config(bg="black")
            lbl.config(bg="black", fg=self.green)

        # highlight selected row (Pip-Boy invert)
        row, lbl = self.data_rows[idx]
        row.config(bg=self.green)
        lbl.config(bg=self.green, fg="black")

        # move selector line to bottom of selected row
        self.update_idletasks()
        y = row.winfo_y() + row.winfo_height()
        self.data_selector.place_configure(y=y)

        # ========= SOUND ======================
        self._play_click()

    # ======================================
    #       BUILD STAT PAGE
    # ======================================


    def _build_stat_page(self, stat):
        bg = tk.Frame(stat, bg="black")
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        bg.lower()

        tk.Label(
            stat,
            text="TOTAL CONDITION 100%",
            fg=self.green,
            bg="black",
            font=self.font_small
        ).place(relx=0.5, rely=0.80, anchor="center")

        tk.Label(
            stat,
            text="NAME",
            fg=self.green,
            bg="black",
            font=self.font_medium
        ).place(relx=0.5, rely=0.87, anchor="center")



        # =====  VAULT BOY GIF =============
        
        self.stat_frames = []
        self.stat_gif_index = 0

        gif_path = os.path.join(ASSETS_DIR, "falloutboy.gif")

        try:
            gif = Image.open(gif_path)

            for i in range(gif.n_frames):
                gif.seek(i)
                frame = gif.copy().convert("RGBA")

                enhancer = ImageEnhance.Brightness(frame)
                frame = enhancer.enhance(1.75) #1.0 = normal

                frame = frame.resize((260, 350), Image.LANCZOS)
                self.stat_frames.append(ImageTk.PhotoImage(frame))

        except Exception as e:
            print("Error loading GIF:", e)

        self.stat_gif_label = tk.Label(stat, bg="black")
        self.stat_gif_label.place(relx=0.5, rely=0.45, anchor="center")
        
        self.animate_stat_gif()

        self.show_page("STAT")

        tk.Label(stat, text="TOTAL CONDITION: 100%", fg=self.green, bg="black",
                 font=self.font_small).place(relx=0.5, rely=0.80, anchor="center")

 
        # ======= LIMB BARS ==============

        self.limbs = {"Left Arm":100,"Right Arm":100,"Left Leg":100,"Right Leg":100,"Torso":100,"Head":100}
        self.limb_bars = {}

        positions = {
            "Left Arm": (0.31, 0.25, "w"),
            "Right Arm": (0.68, 0.25, "e"),
            "Left Leg": (0.31, 0.65, "w"),
            "Right Leg": (0.68, 0.65, "e"),
            "Torso": (0.5, 0.80, "center"),
            "Head": (0.5, 0.10, "center")
        }

        BAR_LENGTH = 100
        BAR_HEIGHT = 12

        for limb, health in self.limbs.items():
            relx, rely, anchor = positions[limb]
            container = tk.Frame(stat, width=BAR_LENGTH, height=BAR_HEIGHT, bg="black")
            container.place(relx=relx, rely=rely, anchor=anchor)

            fill = tk.Frame(container, width=int((health/100)*BAR_LENGTH),
                            height=BAR_HEIGHT, bg=self.green)
            fill.place(x=0, y=0)
            self.limb_bars[limb] = {"container": container, "fill": fill, "max": 100, "current": health}

        self._add_stat_icons(stat) # <------ come back here to fix but ok for now



    # ========= ICONS (STAT) ===============

    def _add_stat_icons(self, stat):
        icon_order = ["wpn", "ammo", "energy", "armor", "helm", "rad"]

        # frame for icons (STAT only)
        self.icon_frame = tk.Frame(stat, bg="black")
        self.icon_frame.place(relx=0.5, rely=0.92, anchor="center")

        # keep references here so Tk never drops them
        self.icon_images = {}
        self.icon_labels = []

        for icon in icon_order:
            path = os.path.join(ASSETS_DIR, "icons", f"{icon}.png")
            print("ICON PATH:",path)
           
            try:
                img = Image.open(path).convert("RGBA").resize((26,26),Image.LANCZOS)
                photo = ImageTk.PhotoImage(img, master=self)
                self.icon_images[icon] = photo # <-- critical reference

                lbl = tk.Label(self.icon_frame, image=photo, bg="black")
                lbl.pack(side="left", padx=10)
                self.icon_labels.append(lbl)

            
            except Exception as e:
                print("ICON LOAD FAILED:", icon, e)
                lbl = tk.Label(
                    self.icon_frame,text=f"[{icon.upper()}]",
                    fg=self.green,bg="black",font=self.font_small)

                lbl.pack(side="left", padx=10)
                self.icon_labels.append(lbl)

            print("ICON LABELS:", len(self.icon_frame.winfo_children()))

         

    # ======================================
    # PAGE SWITCHING/ SHOW PAGE
    # ======================================
    def show_page(self, page_name):
        # click sound once per click
        try:
            if self.click_sound:
                self.click_sound.stop()
                self.click_sound.play()
        except:
            pass

        # bring selected page to front
        self.pages[page_name].tkraise()
        

        # nav highlight (simple)
        for name, btn in self.nav_buttons.items():
            btn.config(bg="black", fg=self.green)

        self.nav_buttons[page_name].config(bg=self.green, fg="black")
        self.current_page = page_name

        self.duck_select_count = 0
        self.evil_duck_active = False

 

        #print("PAGE:", page_name, "children:", len(self.pages[page_name].winfo_children()))     
        #print("CENTER children:", len(self.center_frame.winfo_children()))
        #print("CONTAINER children:", len(self.page_container.winfo_children()))  


# =========================
# SAFE HELPERS 
# =========================

    def _play_sound(self, snd):
        """Plays a pygame Sound safely without crashing your UI."""
        try:
            if snd:
                snd.stop()
                snd.play()
        except Exception as e:
            print("Sound play error:", e)

    def _cancel_timer(self, timer_id_attr):
        """
        Cancels a Tk 'after' timer safely.
        timer_id_attr = string name of the attribute holding the timer id
        e.g. 'evil_duck_timer_id'
        """
        try:
            timer_id = getattr(self, timer_id_attr, None)
            if timer_id:
                self.after_cancel(timer_id)
        except Exception as e:
            print("Timer cancel error:", e)
        finally:
            setattr(self, timer_id_attr, None)

    def _play_click(self):
        """Your standard click sound (keeps it consistent everywhere)."""
        self._play_sound(getattr(self, "click_sound", None))




    # =========================
    # BOTTOM BARS + LEVEL FILL
    # =========================
    def init_bottom_bars(self):
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        bar_h = max(18, int(screen_h * 0.030))

        hp_w = int(screen_w * 0.25)
        lvl_w = int(screen_w * 0.47)
        ap_w = int(screen_w * 0.27)
        LEVEL_TEXT_W = 80
        lvl_fill_w = lvl_w - LEVEL_TEXT_W
        

        self.bottom_frame = tk.Frame(self, bg="black")
        self.bottom_frame.pack(side="bottom", fill="x")

        self.hp_container = tk.Frame(self.bottom_frame, width=hp_w, height=bar_h, bg="black")
        self.lvl_container = tk.Frame(self.bottom_frame, width=lvl_w, height=bar_h, bg="black")
        self.ap_container = tk.Frame(self.bottom_frame, width=ap_w, height=bar_h, bg="black")

        # no gaps
        self.hp_container.pack(side="left")
        self.lvl_container.pack(side="left")
        self.ap_container.pack(side="right")

        for c in (self.hp_container, self.lvl_container, self.ap_container):
            c.pack_propagate(False)

        # HP + AP bars (full)
        self.hp_bar = tk.Frame(self.hp_container, bg=self.green, width=hp_w, height=bar_h)
        self.hp_bar.place(x=0, y=0)

        self.ap_bar = tk.Frame(self.ap_container, bg=self.green, width=ap_w, height=bar_h)
        self.ap_bar.place(x=0, y=0)

        # Level label
        self.level = 1
        self.max_level = 99
        self.level_progress = 0.0
        self.level_speed = 0.20
        self.level_tick_ms = 80

        self.flash_count = 9             # how many  blinks
        self.flash_interval_ms = 90      # blink speed

        self.lvl_text = tk.Label(
            self.lvl_container,
            text=f"LEVEL {self.level}",
            fg="black",
            bg=self.green,
            font=self.font_small
        )
        self.lvl_text.place(x=10, y=bar_h // 2, anchor="w")

        self.update_idletasks()
        lvl_text_w = self.lvl_text.winfo_width()

        # Level fill starts AFTER text and stops before end
        self.lvl_fill_x = lvl_text_w + 10
        self.lvl_fill_max = max(10, lvl_w - self.lvl_fill_x - 6)

        self.lvl_bar_fill = tk.Frame(self.lvl_container, bg=self.green, width=0, height=bar_h)
        self.lvl_bar_fill.place(x=self.lvl_fill_x, y=0)
        self.lvl_text.lift()

        # overlay HP/AP text
        tk.Label(self.hp_container, text="HP 90/90", fg="black", bg=self.green,
                 font=self.font_small).place(relx=0.02, rely=0.5, anchor="w")
        tk.Label(self.ap_container, text="AP 70/70", fg="black", bg=self.green,
                 font=self.font_small).place(relx=0.01, rely=0.5, anchor="w")


    def animate_level_bar(self):
        self.level_progress += self.level_speed

        if self.level_progress >= 100:
            self.level_progress = 0.0
            self.level_up()
            return

        fill_w = int((self.level_progress / 100.0) * self.lvl_fill_max)
        self.lvl_bar_fill.config(width=fill_w)

        self.after(self.level_tick_ms, self.animate_level_bar)

    def level_up(self):
        self.level += 1
        if self.level > self.max_level:
            self.level = 1

        self.lvl_text.config(text=f"LEVEL {self.level}")
        self.lvl_bar_fill.config(width=0)

        self.flash_level(self.flash_count)  #flash effect

    def flash_level(self, remaining):
        """Blink level bar/text, then continue the fill animation."""
        if remaining <= 0:
            # restore normal colors and resume
            self.lvl_bar_fill.config(bg=self.green)
            self.lvl_text.config(bg=self.green, fg="black")
            self.after(200, self.animate_level_bar)
            return

        # toggle: green <-> black
        current = self.lvl_bar_fill.cget("bg")
        new_bg = "black" if current == self.green else self.green

        self.lvl_bar_fill.config(bg=new_bg)

        # Keep label readable during flash
        if new_bg == "black":
            self.lvl_text.config(bg="black", fg=self.green)
        else:
            self.lvl_text.config(bg=self.green, fg="black")

        self.after(self.flash_interval_ms, lambda: self.flash_level(remaining - 1))

    # ======================================
    #          ANIMATIONS
    # ======================================

    def animate_stat_gif(self):
        if self.stat_frames:
            self.stat_gif_label.config(image=self.stat_frames[self.stat_gif_index])
            self.stat_gif_index = (self.stat_gif_index + 1) % len(self.stat_frames)
            self.after(120, self.animate_stat_gif)

    # =========================
    # FLICKER (slow)
    # =========================
    def flicker(self):
        widgets = [self.hp_bar, self.ap_bar, self.lvl_text, self.lvl_bar_fill]
        for w in widgets:
            try:
                w.config(bg=self.green_dim)
            except:
                pass
        self.after(70, self.restore_flicker)

    def restore_flicker(self):
        widgets = [self.hp_bar, self.ap_bar, self.lvl_text, self.lvl_bar_fill]
        for w in widgets:
            try:
                w.config(bg=self.green)
            except:
                pass
        delay = random.randint(1000, 1500)
        self.after(delay, self.flicker)


# --- Run App ---
# ========================CG
if __name__ == "__main__":
    app = PipBoyApp()
    app.mainloop()