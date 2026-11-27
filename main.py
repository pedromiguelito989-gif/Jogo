import random
import math
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, Line, Triangle, RoundedRectangle
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.utils import get_color_from_hex

TITLE = "NEON SUBWAY"
SKINS = [
    ("Neon Runner", (0.1, 0.9, 1, 1)),
    ("Pink Pulse", (1, 0.25, 0.65, 1)),
    ("Lime Flash", (0.55, 1, 0.2, 1)),
    ("Violet Drift", (0.65, 0.4, 1, 1)),
]

class GameWorld(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.reset()
        self.bind(size=lambda *_: self.draw())
        self.bind(pos=lambda *_: self.draw())

    def reset(self):
        self.running = False
        self.elapsed = 0.0
        self.speed = 0.34
        self.lane = 1
        self.jump = 0.0
        self.slide = 0.0
        self.riding = 0.0
        self.distance = 0.0
        self.obstacles = []
        self.spawn_timer = 0.0
        self.score = 0
        self.draw()

    def start(self):
        self.reset()
        self.running = True
        Clock.schedule_interval(self.update, 1/60)

    def stop(self):
        self.running = False

    def update(self, dt):
        if not self.running:
            return
        dt = min(dt, 0.05)
        self.elapsed += dt
        self.distance += dt * self.speed * 100
        self.spawn_timer -= dt
        self.jump = max(0, self.jump - dt)
        self.slide = max(0, self.slide - dt)
        self.riding = max(0, self.riding - dt)
        if self.spawn_timer <= 0:
            typ = random.choices(["train", "barrier", "overhead"], [0.48, 0.32, 0.20])[0]
            lane = random.randrange(3)
            self.obstacles.append({"type": typ, "lane": lane, "z": 1.0, "hit": False})
            self.spawn_timer = random.uniform(1.0, 1.65)
        for ob in self.obstacles:
            ob["z"] -= dt * self.speed
            if 0.09 < ob["z"] < 0.15 and ob["lane"] == self.lane and not ob["hit"]:
                ob["hit"] = True
                if ob["type"] == "train" and self.jump > 0.20:
                    self.riding = 1.2
                    self.score += 1
                elif ob["type"] == "barrier" and self.jump > 0.12:
                    self.score += 1
                elif ob["type"] == "overhead" and self.slide > 0.12:
                    self.score += 1
                else:
                    self.game_over()
                    return
        self.obstacles = [o for o in self.obstacles if o["z"] > -0.1]
        self.speed = min(0.52, 0.34 + self.elapsed * 0.0015)
        self.draw()

    def move(self, direction):
        if self.running:
            self.lane = max(0, min(2, self.lane + direction))
            self.draw()

    def do_jump(self):
        if self.running and self.jump <= 0 and self.slide <= 0:
            self.jump = 0.72

    def do_slide(self):
        if self.running and self.jump <= 0:
            self.slide = 0.65

    def game_over(self):
        self.running = False
        app = App.get_running_app()
        app.show_game_over(self.elapsed, self.score)

    def draw(self):
        self.canvas.clear()
        w, h = self.width, self.height
        if w <= 1 or h <= 1:
            return
        with self.canvas:
            # Night sky and distant city
            Color(0.025, 0.035, 0.11, 1); Rectangle(pos=self.pos, size=self.size)
            Color(0.08, 0.12, 0.27, 1)
            Rectangle(pos=(self.x, self.y+h*0.48), size=(w, h*0.52))
            for i in range(14):
                bx = self.x + i*w/14
                bh = h*(0.08 + (i*7 % 11)*0.012)
                Color(0.08, 0.18, 0.30, 1)
                Rectangle(pos=(bx, self.y+h*0.48), size=(w/17, bh))
                Color(0.1, 0.85, 1, 0.45)
                for j in range(3):
                    Rectangle(pos=(bx+w*0.012, self.y+h*0.50+j*bh*0.24), size=(w*0.009, h*0.009))
            # Track trapezoid
            Color(0.12, 0.14, 0.22, 1)
            Triangle(points=[self.x+w*.34,self.y+h*.48, self.x+w*.66,self.y+h*.48, self.x+w*1.02,self.y, self.x-w*.02,self.y])
            # Rails and sleepers
            for lane_edge in [0.34, 0.445, 0.555, 0.66]:
                Color(0.15, 0.85, 1, 0.9)
                Line(points=[self.x+w*lane_edge,self.y+h*.48,self.x+w*(.5+(lane_edge-.5)*2.2),self.y], width=1.4)
            for k in range(13):
                t = (k/13 + (self.distance/18)%1) % 1
                yy = self.y + h*(.48*(1-t)**1.65)
                half = w*(.16 + .55*t)
                Color(0.28, 0.34, 0.48, 1)
                Line(points=[self.center_x-half, yy, self.center_x+half, yy], width=1+3*t)
            # Side neon lights
            Color(0.0, 0.85, 1, 0.9)
            Line(points=[self.x+w*.33,self.y+h*.48,self.x+w*.02,self.y], width=2)
            Line(points=[self.x+w*.67,self.y+h*.48,self.x+w*.98,self.y], width=2)
            # Obstacles, closer ones larger
            for ob in self.obstacles:
                t = max(0, min(1, 1-ob["z"]))
                yy = self.y+h*(.48*(1-t)**1.65)
                scale = .18 + .9*t
                lane_x = self.x+w*(.39 + ob["lane"]*.11)
                ow, oh = w*.085*scale, h*.19*scale
                if ob["type"] == "train":
                    Color(0.04, 0.45, 0.72, 1)
                    Rectangle(pos=(lane_x-ow/2, yy), size=(ow, oh))
                    Color(0.1, 0.95, 1, 1)
                    Line(rectangle=(lane_x-ow/2, yy, ow, oh), width=2)
                    Color(0.7, 0.95, 1, 1)
                    Rectangle(pos=(lane_x-ow*.34, yy+oh*.58), size=(ow*.22, oh*.18))
                    Rectangle(pos=(lane_x+ow*.12, yy+oh*.58), size=(ow*.22, oh*.18))
                elif ob["type"] == "barrier":
                    Color(1, .25, .42, 1)
                    Rectangle(pos=(lane_x-ow/2, yy), size=(ow, oh*.45))
                    Color(1, .8, .25, 1)
                    Line(points=[lane_x-ow/2,yy+oh*.45,lane_x+ow/2,yy+oh*.45],width=2)
                else:
                    Color(.85, .25, 1, 1)
                    Rectangle(pos=(lane_x-ow/2, yy+oh*.52), size=(ow, oh*.25))
                    Color(.15,.9,1,1)
                    Line(points=[lane_x-ow/2,yy+oh*.52,lane_x+ow/2,yy+oh*.52],width=2)
            # Runner
            px = self.x+w*(.39 + self.lane*.11)
            py = self.y+h*.12 + (h*.16*math.sin((self.jump/.72)*math.pi) if self.jump>0 else 0)
            if self.riding > 0:
                py += h*.10
            skin = App.get_running_app().skin_color
            Color(0,0,0,.25); Ellipse(pos=(px-w*.025,self.y+h*.105), size=(w*.05,h*.018))
            Color(*skin)
            if self.slide > 0:
                RoundedRectangle(pos=(px-w*.045,py), size=(w*.09,h*.045), radius=[(12,)])
            else:
                Ellipse(pos=(px-w*.025,py+h*.065), size=(w*.05,w*.05))
                Color(.08,.1,.2,1)
                RoundedRectangle(pos=(px-w*.028,py), size=(w*.056,h*.075), radius=[(8,)])
                Color(*skin)
                Line(points=[px-w*.02,py+h*.02,px-w*.04,py-h*.005],width=3)
                Line(points=[px+w*.02,py+h*.02,px+w*.04,py-h*.005],width=3)
            # HUD
            Color(0,0,0,.45); RoundedRectangle(pos=(self.x+10,self.top-55),size=(170,43),radius=[12])
            Color(.4,.95,1,1)
            # HUD text drawn with labels by overlay in app
        # no-op: labels are overlaid by app

class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", spacing=4, padding=5)
        self.world = GameWorld()
        root.add_widget(self.world)
        controls = BoxLayout(size_hint_y=None, height=68, spacing=5)
        for label, fn in [("◀ A", lambda *_: self.world.move(-1)),
                          ("S  AGACHAR", lambda *_: self.world.do_slide()),
                          ("D ▶", lambda *_: self.world.move(1)),
                          ("W  PULAR", lambda *_: self.world.do_jump())]:
            b = Button(text=label, background_normal="", background_color=(.05,.35,.55,1),
                       color=(.7,1,1,1), font_size="14sp")
            b.bind(on_press=fn)
            controls.add_widget(b)
        root.add_widget(controls)
        self.hud = Label(text="00:00   |   Sem moedas", size_hint_y=None, height=30, color=(.5,1,1,1))
        root.add_widget(self.hud)
        self.add_widget(root)
        Clock.schedule_interval(self.refresh_hud, .1)

    def refresh_hud(self, dt):
        self.hud.text = f"{int(self.world.elapsed//60):02d}:{int(self.world.elapsed%60):02d}   |   Pontos: {self.world.score}   |   Sem moedas"

class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=24, spacing=14)
        root.add_widget(Label(text="[b]NEON SUBWAY[/b]", markup=True, font_size="34sp", color=(.2,.9,1,1)))
        root.add_widget(Label(text="Corra pelos trilhos neon • sem moedas", color=(.8,.85,1,1)))
        for txt, fn in [("JOGAR", self.play), ("SKINS", self.skins), ("CONFIGURAÇÕES", self.settings)]:
            b = Button(text=txt, size_hint_y=None, height=56, background_normal="", background_color=(.05,.35,.55,1))
            b.bind(on_press=fn); root.add_widget(b)
        self.add_widget(root)

    def play(self, *_):
        app = App.get_running_app()
        app.sm.current = "game"
        app.sm.get_screen("game").world.start()

    def skins(self, *_):
        app = App.get_running_app()
        box = BoxLayout(orientation="vertical", spacing=8, padding=10)
        for name, color in SKINS:
            b = Button(text=name, background_normal="", background_color=color)
            b.bind(on_press=lambda btn, c=color: app.choose_skin(c))
            box.add_widget(b)
        Popup(title="Escolha sua skin", content=box, size_hint=(.8,.65)).open()

    def settings(self, *_):
        app = App.get_running_app()
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        content.add_widget(Label(text="Volume dos efeitos (visual):"))
        volume = Slider(min=0, max=1, value=app.volume)
        content.add_widget(volume)
        content.add_widget(Label(text="Controles: A esquerda • S agachar • D direita • W pular"))
        btn = Button(text="SALVAR", size_hint_y=None, height=48)
        popup = Popup(title="Configurações", content=content, size_hint=(.85,.55))
        btn.bind(on_press=lambda *_: (setattr(app,"volume",volume.value), popup.dismiss()))
        content.add_widget(btn); popup.open()

class NeonSubwayApp(App):
    def build(self):
        self.skin_color = SKINS[0][1]
        self.volume = .7
        self.sm = ScreenManager()
        self.sm.add_widget(MenuScreen(name="menu"))
        self.sm.add_widget(GameScreen(name="game"))
        Window.clearcolor = (.02,.03,.1,1)
        Window.bind(on_key_down=self.on_key_down)
        return self.sm

    def choose_skin(self, color):
        self.skin_color = color

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        if self.sm.current != "game":
            return False
        world = self.sm.get_screen("game").world
        # A = left, S = slide, D = right, W = jump
        if key == 97: world.move(-1)
        elif key == 115: world.do_slide()
        elif key == 100: world.move(1)
        elif key == 119: world.do_jump()
        elif key == 27:
            world.stop(); self.sm.current = "menu"
        return True

    def show_game_over(self, elapsed, score):
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        content.add_widget(Label(text=f"Tempo: {int(elapsed//60):02d}:{int(elapsed%60):02d}\nPontos: {score}\nTente novamente!"))
        again = Button(text="JOGAR DE NOVO", size_hint_y=None, height=48)
        popup = Popup(title="FIM DE JOGO", content=content, size_hint=(.8,.45), auto_dismiss=False)
        again.bind(on_press=lambda *_: (popup.dismiss(), setattr(self.sm,"current","game"), self.sm.get_screen("game").world.start()))
        content.add_widget(again); popup.open()

if __name__ == "__main__":
    NeonSubwayApp().run()
