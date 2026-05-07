from PIL import Image
from itertools import cycle
import argparse
import os
import time

def image_to_ascii(image_path, width=80, charset=None):

    if charset is None:
        chars = '@%#*+=-:. '
    
    else:
        chars = charset

    try:
        img = Image.open(image_path)
    
    except Exception as e:
        print(f"Ошибка при открытии изображения: {e}")
        return None

    img_width, img_height = img.size
    aspect_ratio = img_height/img_width
    height = int(aspect_ratio * width * 0.55)

    img = img.resize((width, height), Image.Resampling.LANCZOS)

    rgb_img = img.convert('RGB')
    rgb_pixel_access = rgb_img.load()

    gray_img = img.convert('L')
    gray_pixel_access = gray_img.load()

    rgb_pixels = []
    gray_pixels = []

    for y in range(height):
        for x in range(width):
            r, g, b = rgb_pixel_access[x, y]
            rgb_pixels.append((r, g, b))

            gray_pixels.append(gray_pixel_access[x, y])

    ascii_lines = []
    for i in range(height):
        start_idx = i * width
        end_idx = start_idx + width

        row_pixels_gray = gray_pixels[start_idx:end_idx]
        row_pixels_rgb = rgb_pixels[start_idx:end_idx]

        row_chars = []
        for idx, gray in enumerate(row_pixels_gray):
            char_index = int(gray / 255 * (len(chars)-1))
            char = chars[char_index]

            r, g, b = row_pixels_rgb[idx]

            colored_char = f"\033[38;2;{r};{g};{b}m{char}\033[0m"
            row_chars.append(colored_char)

        ascii_lines.append(''.join(row_chars))

    return '\n'.join(ascii_lines)


def gif_to_ascii(gif_path, width=80, charset=None, fps=10, loop=True, clear_screen=True):
    
    if charset is None:
        chars = '@%#*+=-:. '
    
    else:
        chars = charset

    try:
        gif = Image.open(gif_path)
    
    except Exception as e:
        print(f"Ошибка при открытии gif: {e}")
        return None

    frames = []
    frame_durations = []

    try:
        while True:
            frame = gif.copy()
            frames.append(frame)
            frame_durations.append(gif.info.get('duration', 100) / 1000.0) # время задержки между кадрами в сек
            gif.seek(gif.tell() + 1)
    
    except Exception as e:
        print(e)

    ascii_frames = []
    for i, frame in enumerate(frames):
        temp_path = f"tmp/temp_frame_{i}.png"
        frame.save(temp_path)

        ascii_frame = image_to_ascii(temp_path, width, chars)
        if ascii_frame:
            ascii_frames.append(ascii_frame)

        os.remove(temp_path)

    try:
        frame_iter = cycle(ascii_frames) if loop else iter(ascii_frames)
        duration_iter = cycle(frame_durations) if loop else iter(frame_durations)

        while True:
            for frame, duration in zip(ascii_frames, frame_durations):
                if clear_screen:
                    print('\033[2J\033[H', end='')

                print(frame)
                time.sleep(duration)

                if not loop and frame == ascii_frames[-1]:
                    return

    except KeyboardInterrupt:
       print("\nАнимация остановлена")
       if clear_screen:
            print('\033[2J\033[H', end='')


def main():

    parser = argparse.ArgumentParser(description='Конвертер в ascii арт')
    parser.add_argument('path', type=str, help='Путь к файлу')
    parser.add_argument('-w', '--width', type=int, default=80, help='Ширина ascii арта в символах (по стандарту 80)')
    parser.add_argument('-c', '--charset', default=None, help='Набор символов (по стандарту @%%#*+=-:. )')

    # Для GIF
    parser.add_argument('-g', '--gif', action='store_true', help='Включить GIF анимации')
    parser.add_argument('-f', '--fps', type=int, default=10, help='FPS для GIF анимации (по стандарту 10)')
    parser.add_argument('-n', '--no-loop', action='store_true', help='Не зацикливать GIF анимацию')
    parser.add_argument('--no-clear', action='store_true', help='Не очищать экран между кадрами')

    args = parser.parse_args()

    is_gif = args.gif or args.path.lower().endswith('.gif')

    if is_gif:
        gif_to_ascii(
            args.path,
            args.width,
            args.charset,
            args.fps,
            loop=not args.no_loop,
            clear_screen=not args.no_clear
        )
    else:
        result = image_to_ascii(
            args.path,
            args.width,
            args.charset
        )

        if result:
            print(result)


if __name__ == "__main__":
    main()