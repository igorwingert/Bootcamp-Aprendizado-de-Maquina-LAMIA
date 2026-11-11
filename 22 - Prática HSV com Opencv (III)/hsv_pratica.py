import cv2
import numpy as np

cap = cv2.VideoCapture(0) # abre a webcam
cor_selecionada = "original"

while True:
    ret, frame = cap.read()
    if not ret: # encerra se nao conseguir capturar a imagem
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV) # converte a imagem de bgr para hsv

    if cor_selecionada == "vermelho":
        mascara1 = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
        mascara2 = cv2.inRange(hsv, np.array([170, 100, 100]), np.array([179, 255, 255]))
        mascara = cv2.bitwise_or(mascara1, mascara2) # junta as duas faixas de vermelho
    elif cor_selecionada == "verde":
        mascara = cv2.inRange(hsv, np.array([35, 80, 50]), np.array([85, 255, 255]))
    elif cor_selecionada == "azul":
        mascara = cv2.inRange(hsv, np.array([90, 80, 50]), np.array([130, 255, 255]))
    else:
        mascara = None

    if mascara is not None:
        resultado = cv2.bitwise_and(frame, frame, mask=mascara) # mostra apenas a cor selecionada
    else:
        resultado = frame.copy() # mantem a imagem original se nao tiver filtro

    cv2.putText(resultado, f"Cor: {cor_selecionada}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2) # escreve a cor selecionada na tela
    cv2.imshow("Filtro HSV Interativo", resultado)

    tecla = cv2.waitKey(1) & 0xFF # verifica qual tecla foi pressionada
    if tecla == ord('r'):
        cor_selecionada = "vermelho"
    elif tecla == ord('g'):
        cor_selecionada = "verde"
    elif tecla == ord('b'):
        cor_selecionada = "azul"
    elif tecla == ord('0'):
        cor_selecionada = "original"
    elif tecla == 27: # encerra ao apertar esc
        break

cap.release() # libera a webcam
cv2.destroyAllWindows() # fecha as janelas abertas