"""A deterministic newspaper, drawn entirely with rectangles."""
import os
import struct
import zlib
import math

W = H = 1024
PAPER = (245, 242, 232)
INK = (24, 42, 57)
RED = (164, 49, 43)
BLUE = (205, 216, 220)
PALE = (232, 235, 228)
pixels = bytearray(bytes(PAPER) * W * H)

# Each glyph is seven rows of five bits.
FONT = {
    'A': ['01110','10001','10001','11111','10001','10001','10001'],
    'B': ['11110','10001','10001','11110','10001','10001','11110'],
    'C': ['01111','10000','10000','10000','10000','10000','01111'],
    'D': ['11110','10001','10001','10001','10001','10001','11110'],
    'E': ['11111','10000','10000','11110','10000','10000','11111'],
    'F': ['11111','10000','10000','11110','10000','10000','10000'],
    'G': ['01111','10000','10000','10111','10001','10001','01111'],
    'H': ['10001','10001','10001','11111','10001','10001','10001'],
    'I': ['11111','00100','00100','00100','00100','00100','11111'],
    'J': ['00111','00010','00010','00010','10010','10010','01100'],
    'K': ['10001','10010','10100','11000','10100','10010','10001'],
    'L': ['10000','10000','10000','10000','10000','10000','11111'],
    'M': ['10001','11011','10101','10101','10001','10001','10001'],
    'N': ['10001','11001','10101','10011','10001','10001','10001'],
    'O': ['01110','10001','10001','10001','10001','10001','01110'],
    'P': ['11110','10001','10001','11110','10000','10000','10000'],
    'Q': ['01110','10001','10001','10001','10101','10010','01101'],
    'R': ['11110','10001','10001','11110','10100','10010','10001'],
    'S': ['01111','10000','10000','01110','00001','00001','11110'],
    'T': ['11111','00100','00100','00100','00100','00100','00100'],
    'U': ['10001','10001','10001','10001','10001','10001','01110'],
    'V': ['10001','10001','10001','10001','10001','01010','00100'],
    'W': ['10001','10001','10001','10101','10101','11011','10001'],
    'X': ['10001','10001','01010','00100','01010','10001','10001'],
    'Y': ['10001','10001','01010','00100','00100','00100','00100'],
    'Z': ['11111','00001','00010','00100','01000','10000','11111'],
    '0': ['01110','10001','10011','10101','11001','10001','01110'],
    '1': ['00100','01100','00100','00100','00100','00100','01110'],
    '2': ['01110','10001','00001','00010','00100','01000','11111'],
    '3': ['11110','00001','00001','01110','00001','00001','11110'],
    '4': ['00010','00110','01010','10010','11111','00010','00010'],
    '5': ['11111','10000','10000','11110','00001','00001','11110'],
    '6': ['01110','10000','10000','11110','10001','10001','01110'],
    '7': ['11111','00001','00010','00100','01000','01000','01000'],
    '8': ['01110','10001','10001','01110','10001','10001','01110'],
    '9': ['01110','10001','10001','01111','00001','00001','01110'],
    ' ': ['00000','00000','00000','00000','00000','00000','00000'],
    '.': ['00000','00000','00000','00000','00000','00110','00110'],
    ',': ['00000','00000','00000','00000','00110','00110','00100'],
    "'": ['00100','00100','00000','00000','00000','00000','00000'],
    '-': ['00000','00000','00000','11111','00000','00000','00000'],
    '–': ['00000','00000','00000','11111','00000','00000','00000'],
    '·': ['00000','00000','00000','00100','00000','00000','00000'],
    ':': ['00000','00110','00110','00000','00110','00110','00000'],
    ';': ['00000','00110','00110','00000','00110','00100','01000'],
    '!': ['00100','00100','00100','00100','00100','00000','00100'],
    '?': ['01110','10001','00001','00010','00100','00000','00100'],
    '(': ['00010','00100','01000','01000','01000','00100','00010'],
    ')': ['01000','00100','00010','00010','00010','00100','01000'],
    '/': ['00001','00010','00010','00100','01000','01000','10000'],
    '+': ['00000','00100','00100','11111','00100','00100','00000'],
    '%': ['11001','11010','00010','00100','01000','01011','10011'],
    '•': ['00000','00000','01110','01110','01110','00000','00000'],
}

def rect(x, y, w, h, color):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x+w)), min(H, int(y+h))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1-x0)
    for yy in range(y0, y1):
        start = (yy*W+x0)*3
        pixels[start:start+len(row)] = row

def line(x, y, xx, yy, color=INK, thickness=3):
    steps = max(abs(xx-x), abs(yy-y), 1)
    for i in range(steps+1):
        rect(round(x+(xx-x)*i/steps)-thickness//2,
             round(y+(yy-y)*i/steps)-thickness//2,
             thickness, thickness, color)

def circle(x, y, radius, color):
    for dy in range(-radius, radius+1):
        dx = math.isqrt(radius*radius-dy*dy)
        rect(x-dx, y+dy, dx*2+1, 1, color)

def border(x, y, w, h, color=INK, t=2):
    rect(x,y,w,t,color); rect(x,y+h-t,w,t,color)
    rect(x,y,t,h,color); rect(x+w-t,y,t,h,color)

def text_width(text, scale=1, spacing=1):
    return sum((2*scale if ch == ' ' and spacing == 0 else 5*scale+spacing)
               for ch in text)-spacing if text else 0

def draw_text(x, y, text, scale=1, color=INK, spacing=1):
    assert x >= 0 and y >= 0
    assert x+text_width(text,scale,spacing) <= W and y+7*scale <= H
    for ch in text:
        for ry, row in enumerate(FONT[ch]):
            for rx, bit in enumerate(row):
                if bit == '1':
                    # Leave a one-pixel gutter in tightly set card type.
                    cell_width = scale-1 if spacing == 0 and scale > 1 and rx == 4 else scale
                    rect(x+rx*scale,y+ry*scale,cell_width,scale,color)
        x += 2*scale if ch == ' ' and spacing == 0 else 5*scale+spacing

def wrap(text, width, scale=1, spacing=1):
    lines, current = [], ''
    for word in text.split():
        assert text_width(word,scale,spacing) <= width, word
        candidate = (current+' '+word).strip()
        if text_width(candidate,scale,spacing) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines

def centered(text, y, scale=1, color=INK, spacing=1, x=0, width=W):
    assert text_width(text,scale,spacing) <= width
    draw_text(x+(width-text_width(text,scale,spacing))//2,y,text,scale,color,spacing)

def block(text, x, y, width, height, scale, color=INK, spacing=1, leading=5):
    lines = wrap(text,width,scale,spacing)
    assert len(lines)*(7*scale+leading)-leading <= height, (text, lines)
    for i, s in enumerate(lines):
        draw_text(x,y+i*(7*scale+leading),s,scale,color,spacing)
    return lines

def fitted_block(text, x, y, width, height, scales, color=INK, leading=5):
    """Measure the complete block before drawing; all bounds are local."""
    for scale in scales:
        if any(text_width(word, scale) > width for word in text.split()):
            continue
        lines = wrap(text, width, scale)
        used_height = len(lines) * (7 * scale + leading) - leading
        if used_height <= height:
            assert all(text_width(s, scale) <= width for s in lines)
            for i, s in enumerate(lines):
                draw_text(x, y + i * (7 * scale + leading), s, scale, color)
            return used_height
    raise AssertionError(('Text does not fit its reserved box', text, width, height))

def polygon(points, color):
    """Fill an integer polygon using deterministic scanline intersections."""
    for y in range(min(p[1] for p in points), max(p[1] for p in points) + 1):
        crossings = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if min(y1, y2) <= y < max(y1, y2):
                crossings.append(x1 + (y-y1) * (x2-x1) // (y2-y1))
        crossings.sort()
        for left, right in zip(crossings[::2], crossings[1::2]):
            rect(left, y, right-left+1, 1, color)

def icon(kind, cx, cy):
    """Eight silhouettes, each confined to a 112 by 72 illustration box."""
    if kind == 'ship':
        polygon([(cx-52,cy+1),(cx+52,cy+1),(cx+33,cy+23),(cx-36,cy+23)],INK)
        rect(cx-37,cy-10,66,11,RED)
        rect(cx+16,cy-27,23,28,INK)
        rect(cx+21,cy-22,12,6,PALE)
        line(cx+24,cy-28,cx+24,cy-34,INK,3)
        for dx in [-48,-16,16]:
            line(cx+dx,cy+31,cx+dx+16,cy+27,INK,3)
            line(cx+dx+16,cy+27,cx+dx+32,cy+31,INK,3)
    elif kind == 'gaza':
        for dx,h in [(-49,37),(-20,59),(10,29),(35,43)]:
            rect(cx+dx,cy+31-h,22,h,INK)
            for yy in range(cy+37-h,cy+22,12):
                rect(cx+dx+6,yy,4,5,PALE)
        polygon([(cx+7,cy-5),(cx+17,cy-17),(cx+10,cy-28),
                 (cx+24,cy-22),(cx+32,cy-34),(cx+34,cy-15),
                 (cx+48,cy-9),(cx+30,cy-4)],RED)
        rect(cx-53,cy+31,110,3,INK)
    elif kind == 'pylon':
        line(cx,cy-33,cx-26,cy+33,INK,4)
        line(cx,cy-33,cx+26,cy+33,INK,4)
        for dy,half in [(-22,26),(-6,38),(13,18)]:
            line(cx-half,cy+dy,cx+half,cy+dy,INK,4)
        line(cx-12,cy-4,cx+24,cy+30,INK,3)
        line(cx+12,cy-4,cx-24,cy+30,INK,3)
        for dx in [-36,36]:
            line(cx+dx,cy-6,cx+dx,cy+6,RED,4)
            line(cx+dx,cy+6,cx+(-53 if dx<0 else 53),cy+13,INK,2)
    elif kind == 'fuel':
        circle(cx-38,cy+9,13,INK)
        rect(cx-38,cy-4,52,27,INK)
        circle(cx+13,cy+9,13,INK)
        rect(cx+28,cy+4,25,22,INK)
        rect(cx+33,cy+8,14,8,PALE)
        rect(cx-49,cy+22,102,5,INK)
        for dx in [-33,8,40]:
            circle(cx+dx,cy+28,7,INK)
            circle(cx+dx,cy+28,3,PALE)
        polygon([(cx-19,cy-5),(cx-29,cy-18),(cx-22,cy-29),
                 (cx-16,cy-17),(cx-7,cy-35),(cx+3,cy-18),
                 (cx-2,cy-4)],RED)
    elif kind == 'cross':
        border(cx-38,cy-33,76,68,INK,3)
        rect(cx-10,cy-26,20,54,RED)
        rect(cx-27,cy-9,54,20,RED)
    elif kind == 'down':
        for dx,h in [(-46,34),(-20,26),(6,17),(32,8)]:
            rect(cx+dx,cy+29-h,14,h,INK)
        line(cx-43,cy-30,cx+36,cy+2,RED,8)
        polygon([(cx+44,cy+8),(cx+17,cy+7),(cx+38,cy-16)],RED)
    elif kind == 'shirt':
        polygon([(cx-18,cy-29),(cx-32,cy-24),(cx-53,cy-3),
                 (cx-37,cy+12),(cx-24,cy+3),(cx-24,cy+32),
                 (cx+24,cy+32),(cx+24,cy+3),(cx+37,cy+12),
                 (cx+53,cy-3),(cx+32,cy-24),(cx+18,cy-29)],INK)
        circle(cx,cy-29,12,PALE)
        rect(cx-18,cy+23,36,4,RED)
        rect(cx+7,cy-9,11,12,RED)
    elif kind == 'gavel':
        line(cx-10,cy-8,cx+33,cy+23,INK,10)
        polygon([(cx-42,cy-6),(cx-10,cy-35),(cx+10,cy-14),(cx-23,cy+15)],INK)
        line(cx-39,cy-6,cx-24,cy+10,RED,5)
        line(cx-11,cy-31,cx+5,cy-15,RED,5)
        rect(cx-34,cy+25,69,7,INK)
        rect(cx-42,cy+32,85,3,RED)

def render():
    # Reset the canvas so repeated calls also produce identical bytes.
    rect(0,0,W,H,PAPER)
    centered('WORLD IN ONE DAY',24,9,spacing=3)
    rect(32,103,960,59,INK)
    centered('FRIDAY 27 NOVEMBER 2026',115,5,PAPER,spacing=2)
    rect(32,162,960,5,RED)

    # A pale drone above a dark coast; the warm blast is a separate focal point.
    rect(32,181,960,339,INK)
    rect(405,181,587,339,BLUE)
    rect(32,419,373,101,(12,29,40))
    for x,y,w,h in [(45,387,48,57),(101,366,53,78),(162,401,44,43),
                    (217,377,38,67),(267,398,63,46),(342,381,46,63)]:
        rect(x,y,w,h,(48,72,83))
        for xx in range(x+9,x+w-5,14):
            rect(xx,y+12,5,9,(225,187,110))
    for y in [460,479,499]:
        line(51,y,180,y,BLUE,2)
        line(217,y+6,381,y+6,BLUE,2)
    # Smoke, jagged fire, and a white-hot center read as an explosion at a glance.
    for x,y,r in [(316,339,30),(332,317,25),(310,296,20)]:
        circle(x,y,r,(87,98,96))
    polygon([(274,414),(251,380),(279,382),(265,349),(294,361),
             (303,329),(318,362),(348,342),(339,376),(374,380),
             (348,401),(357,424)],RED)
    polygon([(279,411),(276,384),(295,390),(306,358),(318,389),
             (343,376),(333,408),(345,424),(293,424)],(239,151,51))
    polygon([(296,419),(302,394),(313,403),(321,389),(332,424)],(255,232,159))
    # Large quadcopter silhouette, including separate rotors, camera and legs.
    for x,y in [(110,249),(277,249),(110,295),(277,295)]:
        line(194,272,x,y,PAPER,9)
        rect(x-34,y-3,68,6,PAPER)
        circle(x,y,8,(229,191,117))
    polygon([(167,258),(214,258),(227,275),(212,288),(170,288),(158,275)],PAPER)
    line(176,287,168,308,PAPER,4)
    line(211,287,220,308,PAPER,4)
    circle(194,291,9,PAPER)
    circle(194,291,4,INK)
    draw_text(54,204,'KUWAIT',2,PAPER)
    rect(427,200,58,4,RED)
    draw_text(427,215,'GULF CRISIS',3,RED)
    fitted_block('DRONE STRIKE IN KUWAIT KILLS TWO ITALIAN TECHNICIANS',
                 427,252,543,206,(6,5),leading=9)
    rect(427,467,543,2,RED)
    fitted_block('TEHRAN DENIES ANY ROLE AS GULF TENSIONS RISE',
                 427,481,543,31,(2,),leading=3)

    stories = [
        ('ship','IRAN SAYS TWO TANKERS HIT NAVAL MINES NEAR HORMUZ','SHIPPING LANES ON EDGE'),
        ('gaza','ISRAELI STRIKES KILL 10 IN GAZA','HAMAS WEIGHS ITS RESPONSE'),
        ('pylon','ZELENSKYY WARNS RUSSIA READIES NEW ATTACK ON THE POWER GRID','KYIV BRACES FOR WINTER STRIKES'),
        ('fuel','FUEL TANKER INFERNO NEAR CAIRO KILLS 31','DRIVER HELD AFTER HIGHWAY FIRE'),
        ('cross','EBOLA CASES PASS 12,000 IN CONGO','FIGHTING DISRUPTS AID WORK'),
        ('down','UK NET MIGRATION FALLS TO 77,000','LOWEST SINCE 1997'),
        ('shirt','GARMENT WORKERS CLASH WITH POLICE IN BANGLADESH','PROTESTS OVER LOW WAGES'),
        ('gavel','DEPARDIEU ORDERED TO STAND TRIAL IN FRANCE','ACTOR FACES ASSAULT CHARGES'),
    ]
    card_width, card_height, gap, margin = 231, 199, 12, 32
    for i,(kind,head,kicker) in enumerate(stories):
        x = margin+(i%4)*(card_width+gap)
        y = 536+(i//4)*(card_height+gap)
        rect(x,y,card_width,card_height,PALE)
        border(x,y,card_width,card_height,INK,1)
        icon(kind,x+card_width//2,y+43)
        # Separate measured boxes: icon ends at 78, type starts at 88,
        # headline ends by 163, red rule at 174, kicker at 183.
        used = fitted_block(head,x+10,y+88,card_width-20,75,(3,2),leading=4)
        assert y+88+used <= y+163 < y+174
        rect(x+10,y+174,card_width-20,2,RED)
        fitted_block(kicker,x+10,y+183,card_width-20,7,(1,),RED,leading=0)
        assert x+card_width <= W-margin and y+card_height <= 946

    rect(32,958,960,2,RED)
    rect(32,962,960,50,INK)
    footer = ('ALSO TODAY: BLACK FRIDAY SHOPPING BEGINS IN THE US · '
              'EUROPE PICKS DE COS TO LEAD THE ECB · '
              'UN SEES WORLD SHIPPING TRADE FLATTENING IN 2026')
    lines=wrap(footer,932,2,1)
    assert len(lines)*(14+5)-5 <= 38
    for i,s in enumerate(lines):
        centered(s,970+i*19,2,PAPER,x=46,width=932)

def encode_png():
    def chunk(kind,data):
        return (struct.pack('>I',len(data))+kind+data+
                struct.pack('>I',zlib.crc32(kind+data)&0xffffffff))
    scanlines=b''.join(bytes([0])+pixels[y*W*3:(y+1)*W*3] for y in range(H))
    return (bytes([137,80,78,71,13,10,26,10])+
            chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+
            chunk(b'IDAT',zlib.compress(scanlines,9))+chunk(b'IEND',b''))

if __name__ == '__main__':
    render()
    directory=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
    os.makedirs(directory,exist_ok=True)
    with open(os.path.join(directory,'entry.png'),'wb') as output:
        output.write(encode_png())
