import cv2 as cv
import numpy as np

mouse_x, mouse_y = 0, 0

def mouse_callback(event, x, y, flags, param):
    global mouse_x, mouse_y
    if event == cv.EVENT_MOUSEMOVE:
        mouse_x, mouse_y = x, y

def main():
    cam = cv.VideoCapture(0)
    
    if not cam.isOpened():
        print("No camera detected.")
        return

    width = int(cam.get(cv.CAP_PROP_FRAME_WIDTH))
    height = int(cam.get(cv.CAP_PROP_FRAME_HEIGHT))
    fps = cam.get(cv.CAP_PROP_FPS)
    if fps == 0.0: fps = 30.0

    fourcc = cv.VideoWriter_fourcc(*'XVID')
    video = cv.VideoWriter('output.avi', fourcc, fps, (width, height))

    window_name = 'Webcam Recorder'
    cv.namedWindow(window_name)
    cv.setMouseCallback(window_name, mouse_callback)

    is_recording = False
    invert_color = False
    flip_h = False
    flip_v = False
    crop_mode = False

    while True:
        ret, frame = cam.read()
        if not ret: break

        if flip_h:
            frame = frame[:, ::-1].copy()

        if flip_v:
            frame = frame[::-1, :].copy()

        if invert_color:
            frame = (255 - frame).astype(np.uint8)

        if crop_mode:
            cw, ch = width // 2, height // 2
            x1 = np.clip(mouse_x - cw // 2, 0, width - cw)
            y1 = np.clip(mouse_y - ch // 2, 0, height - ch)
            cropped = frame[y1:y1+ch, x1:x1+cw]
            frame = cv.resize(cropped, (width, height))

        status_text = []
        if is_recording:
            cv.circle(frame, (20, 25), 7, (0, 0, 255), -1)
            status_text.append("REC")
        
        if invert_color: status_text.append("Invert")
        if flip_h: status_text.append("H-Flip")
        if flip_v: status_text.append("V-Flip")
        if crop_mode: status_text.append("Crop")

        combined_text = " | ".join(status_text)
        cv.putText(frame, combined_text, (40, 35), 
                   cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        if is_recording:
            video.write(frame)

        cv.imshow(window_name, frame)

        key = cv.waitKey(1) & 0xFF
        if key == 27: break
        elif key == 32:
            is_recording = not is_recording
        elif key in [ord('i'), ord('I')]:
            invert_color = not invert_color
        elif key in [ord('h'), ord('H')]:
            flip_h = not flip_h
        elif key in [ord('v'), ord('V')]:
            flip_v = not flip_v
        elif key in [ord('c'), ord('C')]:
            crop_mode = not crop_mode

    cam.release()
    video.release()
    cv.destroyAllWindows()

if __name__ == '__main__':
    main()