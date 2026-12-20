import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

VIDEO_PATH = 'bottle4.mp4'
FPS = 240.0
PX_PER_CM = 112.0
CM_PER_PX = 1.0 / PX_PER_CM
DT = 1.0 / FPS

feature_params = dict(maxCorners=300, qualityLevel=0.1, minDistance=5, blockSize=7)
lk_params = dict(winSize=(15, 15), maxLevel=2,
                 criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03))

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    print("Error al abrir el video.")
else:
    ret, old_frame = cap.read()
    if ret:
        old_gray = cv2.cvtColor(old_frame, cv2.COLOR_BGR2GRAY)
        height, width = old_frame.shape[:2]
        center_x = width / 2.0
        center_y = height / 2.0
        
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

                        if v_r_particle < 0:
                            v_r_list.append(abs(v_r_particle))
                            v_theta_list.append(abs(v_theta_particle))

                    if len(v_r_list) > 0:
                        v_r_mean = np.mean(v_r_list)
                        v_theta_mean = np.mean(v_theta_list)
                        if v_r_mean > 0:
                            x_ratio = v_theta_mean / v_r_mean
                            t = frame_idx * DT
                            datos.append({'t': t, 'v_r': v_r_mean, 'v_theta': v_theta_mean, 'x': x_ratio})

                    p0 = good_new.reshape(-1, 1, 2)
            
            old_gray = frame_gray.copy()
            
            if frame_idx % 30 == 0:
                p0 = cv2.goodFeaturesToTrack(old_gray, mask=None, **feature_params)

            frame_idx += 1

        cap.release()
        
        if datos:
            df = pd.DataFrame(datos)
            window = int(FPS * 0.5) if int(FPS * 0.5) > 0 else 1
            df['x_suavizado'] = df['x'].rolling(window=window, center=True).mean()
            
            valid_data = df.dropna(subset=['x_suavizado'])
            median_val = valid_data['x_suavizado'].median()
            
            print(f"Total frames con datos: {len(df)}")
            print(f"Tiempo real procesado: {df['t'].max():.2f}s")
            print(f"Mediana de x_suavizado: {median_val:.4f}")
            
            closest_phi = valid_data.loc[(valid_data['x_suavizado'] - 1.618033).abs() < 0.15]
            closest_phi_inv = valid_data.loc[(valid_data['x_suavizado'] - 0.618033).abs() < 0.15]
            
            print(f"Frames cerca de 1.618 (+- 0.15): {len(closest_phi)}")
            if len(closest_phi) > 0:
                print(f"  -> Rango en 1.618: {closest_phi['t'].min():.2f}s a {closest_phi['t'].max():.2f}s")
                
            print(f"Frames cerca de 0.618 (+- 0.15): {len(closest_phi_inv)}")
            if len(closest_phi_inv) > 0:
                print(f"  -> Rango en 0.618: {closest_phi_inv['t'].min():.2f}s a {closest_phi_inv['t'].max():.2f}s")
            
            plt.figure(figsize=(10, 6))
            plt.plot(df['t'], df['x'], alpha=0.3, color='gray', label='Dato crudo x(t)')
            plt.plot(df['t'], df['x_suavizado'], color='blue', linewidth=2, label='x(t) Suavizado')
            plt.axhline(y=0.618033, color='gold', linestyle='--', linewidth=2, label='Atractor φ⁻¹ ≈ 0.618')
            plt.axhline(y=1.618033, color='red', linestyle='--', linewidth=2, label='Atractor φ ≈ 1.618')
            plt.title('Video 4: Evolución Temporal de la Partición Cinemática')
            plt.xlabel('Tiempo real (segundos)')
            plt.ylabel('Ratio x = v_θ / |v_r|')
            plt.ylim(0, 4)
            plt.legend()
            plt.grid(True)
            plt.savefig('grafico_atractor_video4.png')
            print("Gráfico guardado como 'grafico_atractor_video4.png'")
        else:
            print("No se extrajeron datos.")