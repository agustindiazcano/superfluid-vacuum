import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# CONFIGURACIÓN DEL EXPERIMENTO
# ==========================================
VIDEO_PATH = 'bottle4.mp4'  # <-- ASEGURATE DE QUE EL NOMBRE ESTÉ BIEN
FPS = 240.0                 # <-- CAMBIÁ AL FPS DE TU CÁMARA LENTA (ej: 120.0 o 240.0)
PX_PER_CM = 112.0
CM_PER_PX = 1.0 / PX_PER_CM
DT = 1.0 / FPS

# Parámetros
feature_params = dict(maxCorners=300, qualityLevel=0.1, minDistance=5, blockSize=7)
lk_params = dict(winSize=(15, 15), maxLevel=2,
                 criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03))

def main():
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        print("Error al abrir el video. Revisá la ruta.")
        return

    ret, old_frame = cap.read()
    if not ret:
        return
    
    old_gray = cv2.cvtColor(old_frame, cv2.COLOR_BGR2GRAY)

    # ---------------------------------------------------------
    # BYPASS DE GUI: ASUMIMOS EL CENTRO DEL VIDEO
    # ---------------------------------------------------------
    height, width = old_frame.shape[:2]
    center_x = width / 2.0
    center_y = height / 2.0
    print(f"Resolución del video: {width}x{height}")
    print(f"Centro fijado automáticamente en: X={center_x:.1f}, Y={center_y:.1f}")
    print("Procesando video en background... bancame un toque.")

    p0 = cv2.goodFeaturesToTrack(old_gray, mask=None, **feature_params)
    
    datos = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        if p0 is not None and len(p0) > 0:
            p1, st, err = cv2.calcOpticalFlowPyrLK(old_gray, frame_gray, p0, None, **lk_params)

            if p1 is not None:
                good_new = p1[st == 1]
                good_old = p0[st == 1]

                v_r_list = []
                v_theta_list = []

                for i, (new, old) in enumerate(zip(good_new, good_old)):
                    a, b = new.ravel()
                    c, d = old.ravel()

                    dx = a - c
                    dy = b - d
                    rx = c - center_x
                    ry = c - center_y
                    r_norm = np.sqrt(rx**2 + ry**2)

                    if r_norm == 0:
                        continue

                    vx = (dx * CM_PER_PX) / DT
                    vy = (dy * CM_PER_PX) / DT

                    ur_x = rx / r_norm
                    ur_y = ry / r_norm
                    ut_x = -ur_y
                    ut_y = ur_x

                    v_r_particle = vx * ur_x + vy * ur_y
                    v_theta_particle = vx * ut_x + vy * ut_y

                    # Solo vectores entrantes
                    if v_r_particle < 0:
                        v_r_list.append(abs(v_r_particle))
                        v_theta_list.append(abs(v_theta_particle))

                if len(v_r_list) > 0:
                    v_r_mean = np.mean(v_r_list)
                    v_theta_mean = np.mean(v_theta_list)
                    x_ratio = v_theta_mean / v_r_mean
                    t = frame_idx * DT
                    datos.append({'t': t, 'v_r': v_r_mean, 'v_theta': v_theta_mean, 'x': x_ratio})

                p0 = good_new.reshape(-1, 1, 2)
        
        old_gray = frame_gray.copy()
        
        # Refrescar puntos y loggear progreso
        if frame_idx % 30 == 0:
            p0 = cv2.goodFeaturesToTrack(old_gray, mask=None, **feature_params)
            if frame_idx % 300 == 0:
                print(f"Procesados {frame_idx} frames...")

        frame_idx += 1

    cap.release()
    print("Procesamiento terminado. Generando datos...")

    # ---------------------------------------------------------
    # GUARDAR Y GRAFICAR (SIN MOSTRAR VENTANA INTERACTIVA)
    # ---------------------------------------------------------
    if not datos:
        print("No se pudieron extraer datos de velocidad. Revisá si el centro es correcto o si hay trazadores visibles.")
        return

    df = pd.DataFrame(datos)
    
    # Suavizado de 0.5 segundos reales
    window = int(FPS * 0.5) if int(FPS * 0.5) > 0 else 1
    df['x_suavizado'] = df['x'].rolling(window=window, center=True).mean()

    df.to_csv('datos_vortice.csv', index=False)
    print(">>> Datos crudos guardados en 'datos_vortice.csv'")

    plt.figure(figsize=(10, 6))
    plt.plot(df['t'], df['x'], alpha=0.3, color='gray', label='Dato crudo x(t)')
    plt.plot(df['t'], df['x_suavizado'], color='blue', linewidth=2, label='x(t) Suavizado')
    plt.axhline(y=0.618033, color='gold', linestyle='--', linewidth=2, label='Atractor φ⁻¹ ≈ 0.618')
    plt.title('Evolución Temporal de la Partición Cinemática')
    plt.xlabel('Tiempo real (segundos)')
    plt.ylabel('Ratio x')
    plt.ylim(0, 2)
    plt.legend()
    plt.grid(True)
    
    # Guardar en vez de mostrar en pantalla
    plt.savefig('grafico_atractor.png')
    print(">>> Gráfico guardado como 'grafico_atractor.png'. Revisá la carpeta.")

if __name__ == '__main__':
    main()