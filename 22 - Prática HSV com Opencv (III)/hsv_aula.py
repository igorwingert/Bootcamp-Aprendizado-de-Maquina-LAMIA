import cv2
import numpy as np

cap = cv2.VideoCapture(0) # abre a webcam

while True:
    _, frame = cap.read() # captura a imagem da webcam
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV) # converte a imagem de bgr para hsv

    low_red = np.array([161, 155, 84])
    high_red = np.array([179, 255, 255])
    red_mask = cv2.inRange(hsv_frame, low_red, high_red) # cria uma mascara para identificar o vermelho
    red = cv2.bitwise_and(frame, frame, mask=red_mask) # mostra apenas a cor identificada

    low_blue = np.array([94, 80, 2])
    high_blue = np.array([126, 255, 255])
    blue_mask = cv2.inRange(hsv_frame, low_blue, high_blue) # cria uma mascara para identificar o azul
    blue = cv2.bitwise_and(frame, frame, mask=blue_mask)

    low_green = np.array([25, 52, 72])
    high_green = np.array([102, 255, 255])
    green_mask = cv2.inRange(hsv_frame, low_green, high_green) # cria uma mascara para identificar o verde
    green = cv2.bitwise_and(frame, frame, mask=green_mask)

    low = np.array([0, 42, 0])
    high = np.array([179, 255, 255])
    mask = cv2.inRange(hsv_frame, low, high) # cria uma mascara para filtrar cores pouco saturadas, como o branco
    result = cv2.bitwise_and(frame, frame, mask=mask)

    cv2.imshow("Frame", frame) # exibe a imagem original
    cv2.imshow("Resultado", result) # exibe a imagem com o filtro aplicado

    key = cv2.waitKey(1)
    if key == 27: # encerra ao apertar esc
        break