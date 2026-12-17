
import cv2
from pyzbar.pyzbar import decode

# from request import get_item

# load the test image with barcode
image = cv2.imread("barcode_test.jpg")

if image is None:
    print("Error: file not found.")
    exit()

# detect and decode barcodes in the image
detected_barcodes = decode(image)

for barcode in detected_barcodes:
    barcode_data = barcode.data.decode("utf-8")
    barcode_type = barcode.type

    print(f"Detected {barcode_type}: {barcode_data}")
