# Create simple icon images for the extension
from PIL import Image, ImageDraw, ImageFont

def create_icon(size, filename):
    # Create image with gradient background
    img = Image.new('RGB', (size, size), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw gradient background (purple)
    for y in range(size):
        r = int(102 + (118 - 102) * (y / size))
        g = int(126 + (75 - 126) * (y / size))
        b = int(234 + (162 - 234) * (y / size))
        draw.rectangle([(0, y), (size, y+1)], fill=(r, g, b))
    
    # Draw AI emoji/text
    try:
        font_size = int(size * 0.6)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # Draw robot emoji
    text = "🤖"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = ((size - text_width) // 2, (size - text_height) // 2 - bbox[1])
    
    draw.text(position, text, fill='white', font=font)
    
    # Save
    img.save(filename)
    print(f"✅ Created {filename}")

# Create icons
create_icon(16, 'd:/mis/extension/icon16.png')
create_icon(48, 'd:/mis/extension/icon48.png')
create_icon(128, 'd:/mis/extension/icon128.png')

print("\n✅ All icons created successfully!")
