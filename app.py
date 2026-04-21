from flask import Flask, render_template, request
from PIL import Image
import cv2
import os

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
COMPRESSED_FOLDER = 'static/compressed'
ENHANCED_FOLDER = 'static/enhanced'


def compress_image(input_path, output_path):
    img = Image.open(input_path)

    
    if img.mode != 'RGB':
        img = img.convert('RGB')

    
    max_size = (800, 800)  
    img.thumbnail(max_size)

    
    img.save(output_path, "JPEG", quality=30)



def enhance_image(input_path, output_path):
   

    img = cv2.imread(input_path)

    
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    l = clahe.apply(l)

    lab = cv2.merge((l, a, b))
    result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    
    gaussian = cv2.GaussianBlur(result, (3, 3), 0)
    result = cv2.addWeighted(result, 1.1, gaussian, -0.1, 0)

    cv2.imwrite(output_path, result)



import os

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['image']

        if file:
            filename = file.filename

            upload_path = os.path.join(UPLOAD_FOLDER, filename)
            compressed_path = os.path.join(COMPRESSED_FOLDER, filename)
            enhanced_path = os.path.join(ENHANCED_FOLDER, filename)

            file.save(upload_path)

            
            compress_image(upload_path, compressed_path)
            enhance_image(compressed_path, enhanced_path)

            original_size = os.path.getsize(upload_path) / 1024           
            compressed_size = os.path.getsize(compressed_path) / 1024 
            enhanced_size = os.path.getsize(enhanced_path) / 1024
            
            logging.info(f"Original Size: {original_size:.2f} KB")
            logging.info(f"Compressed Size: {compressed_size:.2f} KB")
            logging.info(f"Enhanced Size: {enhanced_size:.2f} KB")

            return render_template(
                'index.html',
                original=upload_path,
                compressed=compressed_path,
                enhanced=enhanced_path,
                original_size=round(original_size, 2),
                compressed_size=round(compressed_size, 2),
                enhanced_size=round(enhanced_size, 2)
            )

    return render_template('index.html')
    

if __name__ == '__main__':
    app.run(debug=True)