from PIL import Image
import argparse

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


def main():

    parser = argparse.ArgumentParser(description='Конвертер изображений в ascii арт')
    parser.add_argument('path', type=str, help='Путь к изображению')
    parser.add_argument('-w', '--width', type=int, default=40, help='Ширина ascii арта в символах (по стандарту 40)')
    parser.add_argument('-c', '--charset', default=None, help='Набор символов (по стандарту @%%#*+=-:. )')

    args = parser.parse_args()

    result = image_to_ascii(
        args.path,
        args.width,
        args.charset
    )

    if result:
        print(result)


if __name__ == "__main__":
    main()