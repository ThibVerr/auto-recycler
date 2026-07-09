import cv2
import math
import socket
import threading
from ultralytics import YOLO


def send_data_to_server(ip, port, message):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((ip, port))
        s.sendall(message.encode())
        data = s.recv(1024)
    print('Received', repr(data))

def main():
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)
    raspberry_pi_ip = '192.168.168.167'  # Replace with your Raspberry Pi's IP address
    port = 65432

    # Load model
    model = YOLO("AI/runs/detect/train5/weights/best.pt")

    # Object classes
    classNames = ['PMD', 'Paper', 'Rest']
    class_name = "None"  # Initialize with a default value

    while True:
        success, img = cap.read()
        if not success:
            break

        results = model(img, stream=True)

        # Process coordinates
        for r in results:
            boxes = r.boxes
            if boxes:
                # Reset class_name for this frame
                class_name = "None"

            for box in boxes:
                # Bounding box
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Draw bounding box
                cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

                # Confidence
                confidence = math.ceil(box.conf[0] * 100) / 100
                print(f"Confidence: {confidence}")

                # Class name
                cls = int(box.cls[0])
                class_name = classNames[cls]
                print(f"Class name: {class_name}")

                # Display object details
                org = (x1, y1 - 10)
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.5
                color = (255, 0, 0)
                thickness = 2

                cv2.putText(img, f"{class_name} {confidence:.2f}", org, font, font_scale, color, thickness)

        # Show the image with detections
        cv2.imshow('Webcam', img) 

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == 32:  # Space key pressed  
            threading.Thread(target=send_data_to_server, args=(raspberry_pi_ip, port, class_name)).start()

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()


