from flask import Flask, render_template, request
from pydub import AudioSegment
import os
import time

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
COMPRESSED_FOLDER = 'static/compressed'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)


def get_file_size(path):
    return os.path.getsize(path) / 1024  # KB


def compress_audio(input_path, output_path, bitrate="64k"):
    audio = AudioSegment.from_file(input_path)
    audio.export(output_path, format="mp3", bitrate=bitrate)


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['audio']

        if file:
            input_path = os.path.join(UPLOAD_FOLDER, file.filename)
            output_path = os.path.join(COMPRESSED_FOLDER, "compressed_" + file.filename)

            file.save(input_path)

          
            original_size = get_file_size(input_path)

            
            start_time = time.time()


            compress_audio(input_path, output_path)

            
            end_time = time.time()

            
            compressed_size = get_file_size(output_path)

            
            time_taken = round(end_time - start_time, 3)

            
            reduction = round(((original_size - compressed_size) / original_size) * 100, 2)

            return render_template(
                'index.html',
                original=round(original_size, 2),
                compressed=round(compressed_size, 2),
                reduction=reduction,
                time_taken=time_taken,
                file_path=output_path
            )

    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)