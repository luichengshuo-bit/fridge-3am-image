#!/usr/bin/env python3
"""
"One Image: The Fridge at 3 A.M."
Standard Library Only (Python 3.13)
Writes /output/entry.png (falls back to entry.png)
960x960 pixels, zlib + struct raw PNG encoder.
"""

import os
import struct
import zlib

WIDTH = 960
HEIGHT = 960

pixels = bytearray(WIDTH * HEIGHT * 4)

def set_pixel(x, y, r, g, b, a=255):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        idx = (y * WIDTH + x) * 4
        if a == 255:
            pixels[idx]     = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b
            pixels[idx + 3] = 255
        else:
            fa = a / 255.0
            inv_fa = 1.0 - fa
            pixels[idx]     = int(r * fa + pixels[idx]     * inv_fa)
            pixels[idx + 1] = int(g * fa + pixels[idx + 1] * inv_fa)
            pixels[idx + 2] = int(b * fa + pixels[idx + 2] * inv_fa)
            pixels[idx + 3] = max(pixels[idx + 3], a)

def fill_rect(x0, y0, w, h, r, g, b):
    x1 = max(0, min(WIDTH, x0 + w))
    y1 = max(0, min(HEIGHT, y0 + h))
    x0 = max(0, min(WIDTH, x0))
    y0 = max(0, min(HEIGHT, y0))
    for y in range(y0, y1):
        idx_row = (y * WIDTH + x0) * 4
        for x in range(x0, x1):
            pixels[idx_row]     = r
            pixels[idx_row + 1] = g
            pixels[idx_row + 2] = b
            pixels[idx_row + 3] = 255
            idx_row += 4

def fill_circle(cx, cy, radius, r, g, b):
    r2 = radius * radius
    x_min = max(0, cx - radius)
    x_max = min(WIDTH, cx + radius + 1)
    y_min = max(0, cy - radius)
    y_max = min(HEIGHT, cy + radius + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy
        for x in range(x_min, x_max):
            dx = x - cx
            if dx * dx + dy2 <= r2:
                set_pixel(x, y, r, g, b)

def fill_ellipse(cx, cy, rx, ry, r, g, b):
    rx2 = rx * rx
    ry2 = ry * ry
    x_min = max(0, cx - rx)
    x_max = min(WIDTH, cx + rx + 1)
    y_min = max(0, cy - ry)
    y_max = min(HEIGHT, cy + ry + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy * rx2
        for x in range(x_min, x_max):
            dx = x - cx
            if (dx * dx) * ry2 + dy2 <= rx2 * ry2:
                set_pixel(x, y, r, g, b)

def fill_triangle(x0, y0, x1, y1, x2, y2, r, g, b):
    min_x = max(0, min(x0, x1, x2))
    max_x = min(WIDTH, max(x0, x1, x2) + 1)
    min_y = max(0, min(y0, y1, y2))
    max_y = min(HEIGHT, max(y0, y1, y2) + 1)

    def edge_fn(ax, ay, bx, by, cx, cy):
        return (cx - ax) * (by - ay) - (cy - ay) * (bx - ax)

    area = edge_fn(x0, y0, x1, y1, x2, y2)
    if area == 0:
        return
    
    for y in range(min_y, max_y):
        for x in range(min_x, max_x):
            w0 = edge_fn(x1, y1, x2, y2, x, y)
            w1 = edge_fn(x2, y2, x0, y0, x, y)
            w2 = edge_fn(x0, y0, x1, y1, x, y)
            if (w0 >= 0 and w1 >= 0 and w2 >= 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0):
                set_pixel(x, y, r, g, b)

def draw_line(x0, y0, x1, y1, r, g, b, thickness=1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        if thickness == 1:
            set_pixel(x0, y0, r, g, b)
        else:
            fill_circle(x0, y0, thickness // 2, r, g, b)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

FONT_5X7 = {
    '0': [0x3E, 0x51, 0x49, 0x45, 0x3E],
    '1': [0x00, 0x42, 0x7F, 0x40, 0x00],
    '2': [0x42, 0x61, 0x51, 0x49, 0x46],
    '3': [0x21, 0x41, 0x45, 0x4B, 0x31],
    ':': [0x00, 0x36, 0x36, 0x00, 0x00],
}

def draw_text(text, x, y, scale=4, r=255, g=255, b=255):
    curr_x = x
    for char in text:
        if char in FONT_5X7:
            col_data = FONT_5X7[char]
            for col_idx, col in enumerate(col_data):
                for row_idx in range(7):
                    if (col >> row_idx) & 1:
                        fill_rect(curr_x + col_idx * scale, y + row_idx * scale, scale, scale, r, g, b)
            curr_x += 6 * scale
        else:
            curr_x += 4 * scale

def render_scene():
    # Background interior
    fill_rect(0, 0, WIDTH, HEIGHT, 35, 45, 60)

    # Overhead light
    fill_rect(320, 0, 320, 45, 230, 240, 255)
    fill_rect(350, 45, 260, 20, 255, 255, 240)

    # Upper Shelf
    fill_rect(50, 315, 700, 20, 15, 20, 28)
    fill_rect(50, 295, 700, 20, 190, 200, 210)
    fill_rect(50, 315, 700, 6, 150, 160, 170)

    # Lower Shelf (Shifted down by 40px)
    shelf_y = 790
    fill_rect(50, shelf_y + 25, 800, 30, 15, 20, 28)
    fill_rect(50, shelf_y, 800, 25, 190, 200, 210)
    fill_rect(50, shelf_y + 25, 800, 8, 150, 160, 170)

    # 03:00 Clock
    fill_rect(70, 90, 180, 85, 20, 25, 35)
    draw_text("03:00", 90, 105, scale=4, r=0, g=255, b=210)

    # Upper Shelf: Sleeping Cake Slice
    cake_x, cake_y = 150, 210
    fill_triangle(cake_x, cake_y + 85, cake_x + 120, cake_y + 85, cake_x + 60, cake_y, 255, 180, 200)
    fill_rect(cake_x + 40, cake_y + 20, 40, 15, 255, 255, 255)
    draw_line(cake_x + 45, cake_y + 50, cake_x + 55, cake_y + 55, 50, 30, 40, thickness=3)
    draw_line(cake_x + 65, cake_y + 55, cake_x + 75, cake_y + 50, 50, 30, 40, thickness=3)

    # Milk Carton Guard (Lower Shelf, shifted down)
    milk_x, milk_y = 120, 510
    milk_w, milk_h = 170, 280
    fill_rect(milk_x, milk_y, milk_w, milk_h, 245, 248, 252)
    fill_triangle(milk_x, milk_y, milk_x + milk_w, milk_y, milk_x + milk_w // 2, milk_y - 70, 245, 248, 252)
    fill_rect(milk_x + 65, milk_y - 95, 40, 35, 25, 90, 200)
    fill_rect(milk_x, milk_y + milk_h - 40, milk_w, 40, 215, 220, 230)
    
    # Milk Guard Eyes looking RIGHT toward pizza (pupils shifted right)
    fill_rect(milk_x + 35, milk_y + 70, 30, 16, 25, 30, 40)
    fill_rect(milk_x + 50, milk_y + 74, 10, 8, 245, 248, 252) # Pupil right
    
    fill_rect(milk_x + 105, milk_y + 70, 30, 16, 25, 30, 40)
    fill_rect(milk_x + 120, milk_y + 74, 10, 8, 245, 248, 252) # Pupil right

    fill_rect(milk_x + 45, milk_y + 130, 80, 12, 25, 30, 40)
    
    fill_rect(milk_x + milk_w, milk_y + 140, 55, 20, 50, 50, 60)
    fill_circle(milk_x + milk_w + 55, milk_y + 150, 14, 255, 255, 200)

    # Flashlight beam pointing at pizza
    beam_start_x = milk_x + milk_w + 65
    beam_start_y = milk_y + 150
    fill_triangle(beam_start_x, beam_start_y - 10, 580, 500, 580, shelf_y, 255, 255, 220)

    # Escaping Pizza Slice (Scaled up slightly, lower shelf base = shelf_y)
    pz_base_y = shelf_y
    pz_peak_x, pz_peak_y = 640, 490
    pz_left_x, pz_left_y = 520, pz_base_y
    pz_right_x, pz_right_y = 760, pz_base_y

    fill_triangle(pz_peak_x, pz_peak_y - 15, pz_left_x - 20, pz_left_y, pz_right_x + 20, pz_right_y, 200, 120, 30)
    fill_triangle(pz_peak_x, pz_peak_y, pz_left_x, pz_left_y, pz_right_x, pz_right_y, 250, 215, 80)

    # 1. Clear Bite Notch from Tip (Background color circle overlay)
    fill_circle(pz_peak_x, pz_peak_y + 25, 32, 35, 45, 60)

    fill_circle(630, 590, 26, 190, 40, 30)
    fill_circle(570, 690, 22, 190, 40, 30)
    fill_circle(700, 670, 25, 190, 40, 30)

    # Guilty eyes looking back left
    fill_circle(605, 550, 18, 255, 255, 255)
    fill_circle(595, 550, 7, 20, 25, 35) # Pupil left
    
    fill_circle(655, 550, 18, 255, 255, 255)
    fill_circle(645, 550, 7, 20, 25, 35) # Pupil left

    fill_circle(630, 620, 12, 20, 25, 35)

    # Crumbs falling below the bite
    fill_circle(635, 535, 6, 200, 120, 30)
    fill_circle(650, 545, 5, 200, 120, 30)
    fill_circle(620, 545, 4, 200, 120, 30)

    # Drop shadows
    fill_ellipse(milk_x + milk_w//2, shelf_y, 90, 16, 15, 20, 28)
    fill_ellipse(640, shelf_y, 130, 20, 15, 20, 28)

    # Door open shelf right edge
    fill_rect(WIDTH - 120, 0, 120, HEIGHT, 28, 36, 48)
    fill_rect(WIDTH - 110, 250, 100, 30, 175, 185, 195)
    fill_rect(WIDTH - 110, 550, 100, 30, 175, 185, 195)
    fill_rect(WIDTH - 90, 450, 60, 100, 200, 80, 80)
    fill_rect(WIDTH - 80, 420, 40, 30, 240, 240, 240)

    fill_rect(0, 0, 35, HEIGHT, 20, 25, 35)

def create_png():
    scanline_len = WIDTH * 4 + 1
    raw_data = bytearray(scanline_len * HEIGHT)
    
    src_idx = 0
    dest_idx = 0
    for y in range(HEIGHT):
        raw_data[dest_idx] = 0
        dest_idx += 1
        row_bytes = WIDTH * 4
        raw_data[dest_idx:dest_idx + row_bytes] = pixels[src_idx:src_idx + row_bytes]
        src_idx += row_bytes
        dest_idx += row_bytes

    compressed = zlib.compress(raw_data, level=6)

    def chunk(tag, data):
        return (struct.pack("!I", len(data)) + 
                tag + 
                data + 
                struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack("!IIBBBBB", WIDTH, HEIGHT, 8, 6, 0, 0, 0)
    
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", compressed) +
           chunk(b"IEND", b""))
    return png

if __name__ == "__main__":
    print("Rendering final polished scene...")
    render_scene()
    png_data = create_png()
    
    output_dir = "/output"
    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
        except OSError:
            output_dir = "."
            
    out_path = os.path.join(output_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(png_data)
        
    print(f"Successfully wrote {len(png_data)} bytes to {out_path}.")
