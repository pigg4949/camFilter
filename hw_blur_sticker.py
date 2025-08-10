import cv2
import sys
import numpy as np

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print('카메라를 열 수 없음')
    sys.exit()
    
print('카메라 연결 성공')

w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

fourcc = cv2.VideoWriter.fourcc(*'DIVX')
out = cv2.VideoWriter('hw_blur_sticker.avi', fourcc, fps, (w,h))

# PNG 파일을 투명도와 함께 로드
sticker1 = cv2.imread('./stickers/heart.png', cv2.IMREAD_UNCHANGED)
sticker2 = cv2.imread('./stickers/star.png', cv2.IMREAD_UNCHANGED)
sticker3 = cv2.imread('./stickers/thumb.png', cv2.IMREAD_UNCHANGED)

# 스티커 크기를 4분의 1로 줄임 (128 -> 32)
sticker_size = 32
sticker1 = cv2.resize(sticker1, (sticker_size, sticker_size))
sticker2 = cv2.resize(sticker2, (sticker_size, sticker_size))
sticker3 = cv2.resize(sticker3, (sticker_size, sticker_size))

isDrag = False
oldx = oldy = x = y = 0
blurOn = False
stickerOn = False
current_sticker = None
stickers_on_frame = []  # 프레임에 붙은 스티커들을 저장

    # 투명도를 고려하여 이미지를 오버레이하는 함수
def overlay_transparent(background, overlay, x, y):
    background_width = background.shape[1]
    background_height = background.shape[0]
    
    if x >= background_width or y >= background_height:
        return background
    
    h, w = overlay.shape[0], overlay.shape[1]
    
    # 오버레이할 영역 계산
    if x + w > background_width:
        w = background_width - x
        overlay = overlay[:, :w]
    
    if y + h > background_height:
        h = background_height - y
        overlay = overlay[:h, :]
    
    if x < 0:
        w = w + x
        x = 0
        overlay = overlay[:, -x:]
    
    if y < 0:
        h = h + y
        y = 0
        overlay = overlay[-y:, :]
    
    if w <= 0 or h <= 0:
        return background
    
    # 투명도 처리
    if overlay.shape[2] == 4:  # RGBA
        alpha = overlay[:, :, 3] / 255.0
        
        for c in range(3):
            background[y:y+h, x:x+w, c] = (1 - alpha) * background[y:y+h, x:x+w, c] + alpha * overlay[:, :, c]
    else:  # RGB
        background[y:y+h, x:x+w] = overlay
    
    return background

def mouse_callback(event, x, y, flags, param):
    global isDrag, oldx, oldy, current_sticker, stickers_on_frame
    
    if event == cv2.EVENT_MOUSEMOVE:
        if stickerOn and current_sticker is not None:
            oldx, oldy = x, y
    
    if event == cv2.EVENT_LBUTTONDOWN:  # 좌클릭
        if stickerOn and current_sticker is not None:
            # 스티커를 프레임에 추가
            stickers_on_frame.append({
                'sticker': current_sticker.copy(),
                'x': x - sticker_size//2,  # 스티커 중앙을 마우스 위치로
                'y': y - sticker_size//2
            })

cv2.namedWindow('frame_after')
cv2.setMouseCallback('frame_after', mouse_callback)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # 블러 온오프
    frame_after = frame.copy()
    key = cv2.waitKey(10) & 0xFF
    
    if key == ord('q'):
        blurOn = True
    if key == ord('p'):
        blurOn = False
    if blurOn:
        frame_after = cv2.medianBlur(frame_after, 17)
    
    # 스티커 선택
    if key == ord('1'):
        stickerOn = True
        current_sticker = sticker1
    if key == ord('2'):
        stickerOn = True
        current_sticker = sticker2
    if key == ord('3'):
        stickerOn = True
        current_sticker = sticker3
    
    # 프레임에 붙은 스티커들 그리기
    for sticker_info in stickers_on_frame:
        x, y = sticker_info['x'], sticker_info['y']
        sticker = sticker_info['sticker']
        
        # 투명도를 고려하여 스티커 오버레이
        frame_after = overlay_transparent(frame_after, sticker, x, y)
    
    # 현재 선택된 스티커를 마우스 위치에 미리보기
    if stickerOn and current_sticker is not None:
        if oldx >= 0 and oldy >= 0 and oldx + sticker_size <= w and oldy + sticker_size <= h:
            # 미리보기용 스티커 (반투명)
            preview = current_sticker.copy()
            if preview.shape[2] == 4:  # RGBA인 경우
                preview[:, :, 3] = preview[:, :, 3] // 2  # 알파값을 절반으로
            try:
                frame_after = overlay_transparent(frame_after, preview, oldx - sticker_size//2, oldy - sticker_size//2)
            except:
                pass  # 미리보기 오류 무시

    cv2.imshow('frame_after', frame_after)
    out.write(frame_after)
    
    # esc 
    if key == 27:
        break

cap.release()
out.release()
cv2.destroyAllWindows()