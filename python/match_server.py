from flask import Flask, request, jsonify
from deepface import DeepFace
import logging

# Tắt log thừa của TensorFlow
logging.getLogger('tensorflow').setLevel(logging.ERROR)

app = Flask(__name__)

# Model và Ngưỡng
FACE_MODEL = "Facenet" 
MATCH_THRESHOLD = 0.40 # 👈 (Giữ ngưỡng khắt khe 0.40)

@app.route('/match-faces', methods=['POST'])
def match_faces():
    try:
        data = request.json
        
        if 'template1_base64' not in data or 'template2_base64' not in data:
            return jsonify({'error': 'Missing template1_base64 or template2_base64'}), 400

        # Thêm 'data:image...' tiền tố nếu Base64 của bạn không có
        img1 = "data:image/jpeg;base64," + data['template1_base64']
        img2 = "data:image/jpeg;base64," + data['template2_base64']

        # 1. 🎨 SỬA LỖI: Đặt enforce_detection = True
        #    Điều này BẮT BUỘC DeepFace phải tìm thấy mặt.
        #    Nếu không tìm thấy (do bị che), nó sẽ văng LỖI.
        result = DeepFace.verify(
            img1_path = img1,
            img2_path = img2,
            model_name = FACE_MODEL,
            threshold = MATCH_THRESHOLD,
            enforce_detection = True # 👈 SỬA Ở ĐÂY
        )

        # 2. Xử lý kết quả (Chỉ chạy khi 2 mặt được tìm thấy)
        is_match = result.get('verified', False)
        similarity = result.get('distance', 1.0)

        return jsonify({
            'is_match': is_match,
            'similarity': similarity,
            'threshold': MATCH_THRESHOLD
        }), 200

    except Exception as e:
        # 3. 🎨 LỖI SẼ BỊ BẮT (catch) Ở ĐÂY
        #    (Ví dụ: lỗi "Face could not be detected...")
        #    Chúng ta trả về 200 OK, nhưng báo 'is_match: False'
        print(f"LỖI (Đã bắt lỗi, ví dụ: mặt bị che): {e}")
        return jsonify({'error': str(e), 'is_match': False}), 200

if __name__ == '__main__':
    # Chạy server trên cổng 5001
    app.run(host='0.0.0.0', port=5001)