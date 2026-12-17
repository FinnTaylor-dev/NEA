import cv2
from pyzbar.pyzbar import decode

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

print("Starting barcode scanner... Press 'q' to quit.")

while True:
    success, frame = cap.read()
    if not success:
        print("Failed to capture frame from webcam.")
        break

    for barcode in decode(frame):
        x, y, w, h = barcode.rect
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        barcode_data = barcode.data.decode("utf-8")
        barcode_type = barcode.type

        text = f"{barcode_data} ({barcode_type})"
        cv2.putText(
            frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
        )

        print(f"Found Barcode -> Type: {barcode_type}, Data: {barcode_data}")

    cv2.imshow("Real-time Barcode Scanner", frame)  #

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print("Scanner stopped.")
