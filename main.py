from PIL import Image, ImageOps
from random import randrange

def gen_strip(width, height, tile_path="tile5.png"):
    """Load a tile image and repeat it horizontally to fill the strip"""
    tile = Image.open(tile_path).convert("RGB")
    tile_width, tile_height = tile.size

    # Resize tile height if needed
    if tile_height != height:
        tile = tile.resize((tile_width, height))
        tile_width, tile_height = tile.size

    # Create the full-width strip by repeating the tile
    strip = Image.new("RGB", (width, height))
    for x in range(0, width, tile_width):
        strip.paste(tile, (x, 0))

    return strip

def gen_stereogram(depth, strips=8, levels=48, zoom=1, invert_depth=False):
    strip_width = depth.size[0] // (strips - 5)
    print(f"Strip width: {strip_width}")
    
    width = strip_width * strips
    height = depth.size[1]
    img = Image.new("RGB", (width, height))

    strip = gen_strip(strip_width, height)
    strip_pix = strip.load()

    depth = depth.convert('L') 

    if invert_depth:
        depth = ImageOps.invert(depth)

    depth_pix = depth.load()
    img_pix = img.load()

    for y in range(img.size[1]):
        # Copy base strip at the beginning
        for x in range(strip_width):
            img_pix[x, y] = strip_pix[x, y]

        # Repeat strip 2x to build context before depth shift
        for x in range(strip_width, strip_width * 3):
            img_pix[x, y] = img_pix[x - strip_width, y]

        # Apply depth shifting based on depth map
        for x in range(depth.size[0]):
            depth_value = depth_pix[x, y] / 255.0
            depth_offset = int(round(depth_value * levels)) * zoom
            tx = x + strip_width * 3
            source_x = tx - strip_width + depth_offset

            if 0 <= source_x < width:
                img_pix[tx, y] = img_pix[source_x, y]
            else:
                img_pix[tx, y] = (0, 0, 0)  # Fallback to black

        # Fill the rest of the image by repeating the pattern
        for x in range(strip_width * 3 + depth.size[0], img.size[0]):
            img_pix[x, y] = img_pix[x - strip_width, y]

    return img

def main():
    depth = Image.open("death_map3.png")  # ✅ wird hier korrekt geladen
    stereo = gen_stereogram(depth, strips=12, levels=64, zoom=1, invert_depth=False)
    stereo.show()
    stereo.save("output_stereogram.png")


if __name__ == "__main__":
    main()
