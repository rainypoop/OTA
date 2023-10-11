# Hand-built SVG schematic of the two-stage Miller OTA
S=[]; W,H=900,560
def L(*pts): S.append('<polyline fill="none" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>')
def T(x,y,s,a='start',sz=13): S.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{sz}">{s}</text>')
def dot(x,y): S.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#191919"/>')
def fet(x,yd,gate='L',p=False,name='',size=''):
    """channel at x; drain at (x,yd), source at (x,yd+60); gate on left/right. returns gate point"""
    ys=yd+60; s=-1 if gate=='L' else 1
    L((x,yd),(x,yd+15),(x+18*s*-1*-1*0,yd+15)) # drain lead
    L((x,yd+15),(x-0,yd+15)); L((x,ys-15),(x,ys))
    # channel bar
    L((x,yd+12),(x,ys-12))
    gx=x+s*12; L((gx,yd+15),(gx,ys-15))
    if p:
        S.append(f'<circle cx="{gx+s*6}" cy="{yd+30}" r="5" fill="white"/>'); L((gx+s*11,yd+30),(gx+s*30,yd+30)); g=(gx+s*30,yd+30)
    else:
        L((gx,yd+30),(gx+s*30,yd+30)); g=(gx+s*30,yd+30)
    T(x-s*10, yd+26, name, 'end' if gate=='R' else 'start', 13)
    T(x-s*10, yd+42, size, 'end' if gate=='R' else 'start', 11)
    return g
VDD=50
L((60,VDD),(840,VDD)); T(60,VDD-10,'VDD')
GND=500; L((60,GND),(840,GND)); T(60,GND+20,'VSS')
# PMOS mirror M3 (diode, gate right) and M4 (gate left)
g3=fet(300,VDD,'R',True,'M3','8 / 1'); g4=fet(420,VDD,'L',True,'M4','8 / 1')
L(g3,g4); mx=(g3[0]+g4[0])/2; L((mx,g3[1]),(mx,140),(300,140)); dot(300,140); dot(mx,g3[1])
L((300,110),(300,170)); L((420,110),(420,170))
# input pair M1 (gate left), M2 (gate right)
g1=fet(300,170,'L',False,'M1','6 / 1'); g2=fet(420,170,'R',False,'M2','6 / 1')
L(g1,(g1[0]-20,g1[1])); T(g1[0]-25,g1[1]+5,'IN−','end'); L(g2,(g2[0]+20,g2[1])); T(g2[0]+25,g2[1]+5,'IN+')
L((300,230),(300,260),(420,260),(420,230)); dot(360,260)
# tail M5
L((360,260),(360,330)); g5=fet(360,330,'L',False,'M5','1.2 / 1'); L((360,390),(360,GND))
# bias M8 (diode) with IB
L((160,VDD),(160,95)); S.append('<circle cx="160" cy="125" r="28" fill="white"/>'); L((160,108),(160,142)); L((152,132),(160,144),(168,132))
T(198,122,'IB'); T(198,138,'8 µA',sz=11)
L((160,153),(160,330)); g8=fet(160,330,'R',False,'M8','1.2 / 1'); L((160,390),(160,GND))
L(g8,g5); L((g8[0]-10,g8[1]),(g8[0]-10,315),(160,315)); dot(160,315); dot(g8[0]-10,g8[1])
# second stage M6 (pmos, gate left) and M7 (nmos, gate left)
g6=fet(700,VDD,'L',True,'M6','74.7 / 1'); L((700,110),(700,330))
L((420,140),(560,140)); dot(420,140); L((560,140),(560,g6[1]),g6)
g7=fet(700,330,'L',False,'M7','5.6 / 1'); L((700,390),(700,GND))
L((g5[0]+0,g5[1]),(g5[0],g5[1])); L(g7,(g7[0]-20,g7[1]),(g7[0]-20,420),(250,420),(250,g8[1])); dot(250,g8[1])
# Miller compensation: n2 -> Rz -> Cc -> out
L((560,140),(560,215)); dot(560,140)
# resistor zigzag horizontal from 560 to 610 at y=230
L((560,215),(560,230),(570,230),(575,220),(585,240),(595,220),(605,240),(610,230),(625,230)); T(585,212,'Rz 7 kΩ','middle',12)
L((625,230),(635,230)); L((635,215),(635,245)); L((643,215),(643,245)); L((643,230),(700,230)); dot(700,230); T(639,268,'Cc 0.7 pF','middle',12)
L((700,230),(800,230)); dot(800,230); T(808,226,'OUT')
L((800,230),(800,330)); L((785,330),(815,330)); L((785,340),(815,340)); L((800,340),(800,GND)); T(822,340,'CL 2 pF')
T(450,545,'Two-stage Miller-compensated OTA, SKY130 1.8 V devices (W / L in µm)','middle',13)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/><g stroke="#191919" stroke-width="2" font-family="Helvetica, Arial, sans-serif" fill="#191919" stroke-linecap="round" stroke-linejoin="round"><g>'+''.join(s for s in S if not s.startswith('<text'))+'</g><g stroke="none">'+''.join(s for s in S if s.startswith('<text'))+'</g></g></svg>'
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),'plots','schematic.svg'),'w').write(svg)
