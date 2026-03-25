from PIL import Image


def resize_image(image_path, size, output_path):
    image = Image.open(image_path)
    width = size[0]
    height = size[1]
    if width < height:
        new_width = int(height * (4 / 3))  # Вычисление новой ширины с соотношением 4:3
        image.resize((new_width, height))
        image.save(output_path, quality=100, optimize=True)
    else:
        new_width = int(height * (4 / 3))  # Вычисление новой ширины с соотношением 4:3

        # Обрезка изображения
        left = (width - new_width) // 2
        right = left + new_width
        crop_image = image.crop((left, 0, right, height))

        # Сохранение изображения
        crop_image.save(output_path)