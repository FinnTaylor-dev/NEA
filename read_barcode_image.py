import cv2
from pyzbar.pyzbar import decode

# Load the image containing one or more barcodes
image = cv2.imread("barcode_sample.png")

if image is None:
    print("Error: Could not load image file.")
    exit()

# Detect and decode barcodes in the image
detected_barcodes = decode(image)

for barcode in detected_barcodes:
    # Extract decoded data string and barcode symbology
    barcode_data = barcode.data.decode("utf-8")
    barcode_type = barcode.type

    print(f"Detected {barcode_type}: {barcode_data}")

    # Draw a bounding rectangle around the barcode
    (x, y, w, h) = barcode.rect
    cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # Display the decoded text above the box
    cv2.putText(
        image,
        f"{barcode_data} ({barcode_type})",
        (x, y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        2,
    )

# Display the annotated image
cv2.imshow("Barcode Reader", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
