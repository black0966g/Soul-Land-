import math, random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, Line, Triangle
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp

# Android-first Kivy edition of ASCENSION: WILD REALM.
# Logical game space is 1920x1080 and scales to the phone screen.
STAGES = ["Mortal", "Qi Awakening", "Spirit Foundation", "Core Formation",
          "Nascent Soul", "Heavenly Ascendant"]

def hash_rng(cx, cy):
    return random.Random(38127 + cx * 928371 + cy * 689287)

class World(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.player=[0.0,0.0]
        self.hp=100; self.energy=100; self.xp=0; self.level=1; self.essence=0; self.stage=0
        self.enemies=[]
        self.move=[0,0]; self.facing=[0,1]
        self.attack_flash=0; self.skill_flash=0; self.dash_cd=0
        self.joy_touch=None; self.joy_origin=(0,0); self.joy_vec=[0,0]
        self.buttons={}
        self.spawn_initial()
        Clock.schedule_interval(self.update,1/60)

    def spawn_initial(self):
        random.seed(934)
        for _ in range(8):
            self.spawn_enemy(random.randint(-700,700),random.randint(-700,700))

    def spawn_enemy(self,x,y):
        self.enemies.append({"x":float(x),"y":float(y),"hp":60,"cool":0})

    def on_size(self,*args):
        self.draw()

    def update(self,dt):
        dt=min(dt,.04)
        dx,dy=self.move
        if dx or dy:
            length=math.hypot(dx,dy) or 1
            dx/=length; dy/=length
            self.facing=[dx,dy]
            self.player[0]+=dx*330*dt; self.player[1]+=dy*330*dt
        self.energy=min(100,self.energy+12*dt)
        self.attack_flash=max(0,self.attack_flash-dt)
        self.skill_flash=max(0,self.skill_flash-dt)
        self.dash_cd=max(0,self.dash_cd-dt)
        dead=[]
        for e in self.enemies:
            vx=self.player[0]-e["x"]; vy=self.player[1]-e["y"]
            dist=math.hypot(vx,vy)
            if 65<dist<520:
                e["x"]+=vx/dist*105*dt; e["y"]+=vy/dist*105*dt
            if dist<65:
                e["cool"]-=dt
                if e["cool"]<=0:
                    self.hp-=7; e["cool"]=.8
            if e["hp"]<=0: dead.append(e)
        for e in dead:
            self.enemies.remove(e); self.essence+=1; self.xp+=45
            while self.xp>=self.level*100:
                self.xp-=self.level*100; self.level+=1; self.hp=min(100,self.hp+20)
            self.spawn_enemy(self.player[0]+random.randint(-850,850),
                             self.player[1]+random.randint(-850,850))
        if self.hp<=0:
            self.hp=100; self.player=[0,0]
        self.draw()

    def attack(self):
        if self.attack_flash>0: return
        self.attack_flash=.25
        near=[e for e in self.enemies if math.hypot(e["x"]-self.player[0],e["y"]-self.player[1])<120]
        if near: min(near,key=lambda e:math.hypot(e["x"]-self.player[0],e["y"]-self.player[1]))["hp"]-=30+self.level*4

    def skill(self):
        if self.energy<35: return
        self.energy-=35; self.skill_flash=.5
        for e in self.enemies:
            if math.hypot(e["x"]-self.player[0],e["y"]-self.player[1])<250:
                e["hp"]-=48+self.level*5

    def dash(self):
        if self.energy>=15 and self.dash_cd<=0:
            self.energy-=15; self.dash_cd=1.2
            self.player[0]+=self.facing[0]*190; self.player[1]+=self.facing[1]*190

    def breakthrough(self):
        if self.essence>=3 and self.level>=3 and self.stage<len(STAGES)-1:
            self.essence-=3; self.stage+=1; self.level+=2
            self.hp=100; self.energy=100

    def touch_down(self,touch):
        x,y=touch.x,touch.y
        # Right-side action buttons
        if x>self.width*.70 and y<self.height*.43:
            idx=int((self.height*.43-y)/(self.height*.43/2))
            if idx==0: self.attack()
            elif idx==1: self.skill()
            elif idx==2: self.dash()
            else: self.breakthrough()
            return True
        # Left bottom joystick
        if x<self.width*.38 and y<self.height*.42:
            self.joy_touch=touch; self.joy_origin=(x,y); self.set_joy(x,y)
            return True
        return False

    def set_joy(self,x,y):
        ox,oy=self.joy_origin
        dx=x-ox; dy=y-oy
        r=dp(58); length=math.hypot(dx,dy)
        if length>r: dx*=r/length; dy*=r/length
        self.move=[dx/r,dy/r]

    def on_touch_down(self,touch):
        if self.touch_down(touch):
            touch.grab(self); return True
        return super().on_touch_down(touch)

    def on_touch_move(self,touch):
        if touch.grab_current is self and touch is self.joy_touch:
            self.set_joy(touch.x,touch.y); return True
        return super().on_touch_move(touch)

    def on_touch_up(self,touch):
        if touch.grab_current is self:
            if touch is self.joy_touch:
                self.joy_touch=None; self.move=[0,0]
            touch.ungrab(self); return True
        return super().on_touch_up(touch)

    def draw(self):
        if self.width<=0 or self.height<=0: return
        self.canvas.clear()
        sx=self.width/1920; sy=self.height/1080
        scale=min(sx,sy)
        ox=(self.width-1920*scale)/2; oy=(self.height-1080*scale)/2
        camx=self.player[0]-960; camy=self.player[1]-540
        with self.canvas:
            # Base terrain and generated chunk details
            Color(.12,.24,.20,1); Rectangle(pos=(0,0),size=self.size)
            mincx=math.floor(camx/720)-1; maxcx=math.floor((camx+1920)/720)+1
            mincy=math.floor(camy/720)-1; maxcy=math.floor((camy+1080)/720)+1
            for cy in range(mincy,maxcy+1):
                for cx in range(mincx,maxcx+1):
                    rng=hash_rng(cx,cy)
                    x0=ox+(cx*720-camx)*scale; y0=oy+(cy*720-camy)*scale
                    Color(.16,.29,.24,1); Rectangle(pos=(x0,y0),size=(720*scale,720*scale))
                    for _ in range(34):
                        wx=cx*720+rng.randrange(30,690); wy=cy*720+rng.randrange(30,690)
                        x=ox+(wx-camx)*scale; y=oy+(wy-camy)*scale
                        if -70<x<self.width+70 and -70<y<self.height+70:
                            r=rng.randrange(17,30)*scale
                            Color(.20,.35,.26,1); Ellipse(pos=(x-r,y-r*.3),size=(r*2,r))
                            Color(.28,.46,.31,1); Ellipse(pos=(x-r*.65,y-r*2),size=(r*1.3,r*1.5))
                    for _ in range(9):
                        wx=cx*720+rng.randrange(720); wy=cy*720+rng.randrange(720)
                        x=ox+(wx-camx)*scale; y=oy+(wy-camy)*scale
                        Color(.36,.43,.43,1); Ellipse(pos=(x-9*scale,y-5*scale),size=(18*scale,12*scale))
            # spirit beasts
            for e in self.enemies:
                x=ox+(e["x"]-camx)*scale; y=oy+(e["y"]-camy)*scale
                if -50<x<self.width+50 and -50<y<self.height+50:
                    Color(.27,.16,.40,1); Ellipse(pos=(x-27*scale,y-25*scale),size=(54*scale,54*scale))
                    Color(1,.22,.43,1); Ellipse(pos=(x-13*scale,y-5*scale),size=(7*scale,7*scale)); Ellipse(pos=(x+6*scale,y-5*scale),size=(7*scale,7*scale))
                    Color(.12,.08,.16,1); Rectangle(pos=(x-28*scale,y+34*scale),size=(56*scale,5*scale))
                    Color(.95,.22,.42,1); Rectangle(pos=(x-28*scale,y+34*scale),size=(56*scale*max(0,e["hp"]/60),5*scale))
            # hero with original blue spirit-warrior design
            px=ox+960*scale; py=oy+540*scale
            Color(.04,.08,.12,.5); Ellipse(pos=(px-35*scale,py-37*scale),size=(70*scale,20*scale))
            Color(.08,.22,.46,1); Triangle(points=[px-25*scale,py+28*scale,px+25*scale,py+28*scale,px,py-52*scale])
            Color(.16,.40,.68,1); Ellipse(pos=(px-17*scale,py+22*scale),size=(34*scale,42*scale))
            Color(.88,.70,.58,1); Ellipse(pos=(px-15*scale,py+52*scale),size=(30*scale,30*scale))
            Color(.04,.07,.14,1); Ellipse(pos=(px-18*scale,py+69*scale),size=(36*scale,22*scale))
            Color(.25,.85,1,.8); Line(circle=(px,py,48*scale),width=2*scale)
            fx,fy=self.facing; perp=(-fy,fx)
            for sign in (-1,1):
                bx=px+perp[0]*18*scale*sign+fx*10*scale
                by=py+perp[1]*18*scale*sign+fy*10*scale
                Color(.72,.91,1,1); Line(points=[bx,by,bx+fx*55*scale,by+fy*55*scale],width=5*scale)
            if self.skill_flash>0:
                Color(.30,.90,1,.75); Line(circle=(px,py,250*scale*(1-self.skill_flash/.5)),width=5*scale)
            # heads-up display
            Color(.02,.07,.11,.88); Rectangle(pos=(dp(12),self.height-dp(112)),size=(dp(340),dp(100)))
            Color(.36,.88,.85,1); Line(rectangle=(dp(12),self.height-dp(112),dp(340),dp(100)),width=1.5)
            # Touch joystick
            jx,jy=dp(105),dp(112)
            Color(.50,.88,.90,.20); Ellipse(pos=(jx-dp(58),jy-dp(58)),size=(dp(116),dp(116)))
            Color(.65,.95,.96,.65); Ellipse(pos=(jx-dp(22)+self.move[0]*dp(35),jy-dp(22)+self.move[1]*dp(35)),size=(dp(44),dp(44)))
            # action pads
            labels=["HIT","BURST","DASH","BREAK"]
            for i,txt in enumerate(labels):
                col=i%2; row=i//2
                bx=self.width-dp(170)+col*dp(78); by=dp(55)+row*dp(80)
                Color(.04,.22,.32,.88); Ellipse(pos=(bx,by),size=(dp(66),dp(66)))
                Color(.48,.91,.91,1); Line(circle=(bx+dp(33),by+dp(33),dp(33)),width=1.4)
        # text labels are widgets, drawn as canvas instructions to stay cheap
        self._draw_text(sx,sy,ox,oy)

    def _draw_text(self,sx,sy,ox,oy):
        # Use Window canvas labels through a lightweight overlay
        if hasattr(self,'hud_label'):
            self.hud_label.text=(f"ASCENSION  •  {STAGES[self.stage]}  •  Lv {self.level}\n"
                f"HP {int(self.hp)}   ENERGY {int(self.energy)}   ESSENCE {self.essence}\n"
                f"Endless realm  |  Move • HIT • BURST • DASH • BREAK")
            self.hud_label.pos=(dp(22),self.height-dp(106))
            self.hud_label.size=(dp(340),dp(94))

class AscensionApp(App):
    def build(self):
        Window.fullscreen='auto'
        Window.clearcolor=(.04,.09,.12,1)
        root=FloatLayout()
        world=World(size_hint=(1,1))
        hud=Label(text="",size_hint=(None,None),size=(dp(340),dp(94)),
                  pos=(dp(22),Window.height-dp(106)),halign='left',valign='middle',
                  color=(.85,1,1,1),font_size=dp(14),bold=True)
        hud.bind(size=lambda inst,val:setattr(inst,'text_size',val))
        world.hud_label=hud
        root.add_widget(world); root.add_widget(hud)
        return root

if __name__=="__main__":
    AscensionApp().run()
