import cv2
import numpy as np


class QualityInspector:
    @staticmethod
    def inspect_image(image_bytes: bytes) -> dict:
        # 1. Converter os bytes da imagem para o formato OpenCV
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise ValueError("Formato de imagem inválido")

        # 2. Pré-processamento (Tons de cinza e desfoque para reduzir ruído)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # 3. Binarização (Transformar em preto e branco para achar anomalias)
        # Usamos Otsu's thresholding, que encontra o limiar ideal automaticamente
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        # 4. Encontrar contornos (os "pontos escuros" na imagem)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # 5. Lógica de Decisão
        defect_area = 0.0
        if contours:
            # Pega o maior contorno encontrado
            largest_contour = max(contours, key=cv2.contourArea)
            defect_area = cv2.contourArea(largest_contour)

        # Se a área do defeito for maior que 500 pixels, é uma peça com defeito
        is_defect = defect_area > 500

        # Calcula uma "confiança" baseada na área
        confidence = min(defect_area / 2000.0, 1.0) if is_defect else (1.0 - (defect_area / 500.0))
        confidence = max(0.50, min(confidence, 0.99))  # Mantém entre 50% e 99%

        return {
            "result": "DEFECT" if is_defect else "OK",
            "confidence": round(confidence, 4),
            "defect_area": round(defect_area, 2),
        }
