
import matplotlib.pyplot as plt
import numpy as np
import solver_array
import math

# Recopilación de datos del usuario

n_sensor = int(input("Número de sensor (1-8): "))
dt = float(input("Intervalo de tiempo del experimento (s): "))
profundidad = float(input("Profundidad total de la pared (m): "))
k = float(input("Conductividad térmica (W/mK): "))
c = float(input("Calor específico (J/kgK): "))
rho = float(input("Densidad (kg/m3): "))
h_ext = float(input("Coeficiente de convección exterior (W/m2K): "))
h_int = float(input("Coeficiente de convección interior (W/m2K): "))
t_ext = float(input("Temperatura exterior (°C): "))
V_int = float(input("Volumen interior del prisma (m3): "))
A_int = float(input("Superficie interior total del prisma (m2): "))

rho_air = 1.2
c_air = 1005

# Se leen los datos experimentales

experimental = []

archivo = input("Introducir nombre de archivo de experimento: ")

with open(archivo, "r", encoding="utf-8") as r:
    for row in r:
        cleaned = row.strip()
        if cleaned:
            experimental.append([float(x) for x in cleaned.split()])

# Temperatura inicial aproximada del aire:

t_air_initial = experimental[0][n_sensor]

experimental_specific = [fila[n_sensor] for fila in experimental]

it = len(experimental) - 1

# Cálculo del paso espacial

alpha = k / (c * rho)
dn = math.sqrt((alpha * dt) / 0.278)

# Resolución del modelo

pared_historial, aire_historial = solver_array.resolver_termica(
    dn, dt,
    profundidad / 3, profundidad / 3, profundidad / 3,
    k, k, k,
    c, c, c,
    rho, rho, rho,
    h_ext, h_int,
    t_ext, t_air_initial,
    V_int, A_int,
    rho_air, c_air,
    it
)

# Temperatura de la superficie interior de la pared

t_inner = pared_historial[:, -1]

# Ahora se determina si se quiere abrir la gráfica o calcular el RMSE (no se pueden ambas a la vez jejeje)

funcion = input("Abrir la gráfica o calcular RMSE? (g/r): ")
if funcion != "g" and funcion != "r":
    print("Opción no válida.")
    exit()
else:
    if funcion == "g":
        # Gráfica de comparación de temperaturas de pared
        plt.figure()
        plt.plot(t_inner, label="Modelo: superficie interior de la pared")
        plt.plot(experimental_specific, label="Experimento: sensor seleccionado",
                linestyle="--")

        plt.xlabel("Tiempo (pasos)")
        plt.ylabel("Temperatura (°C)")
        plt.title("Comparación entre simulación y experimento")
        plt.legend()
        plt.grid(True)
        plt.show()

        # Evolución de la temperatura del aire calculada

        plt.figure()
        plt.plot(aire_historial, label="Temperatura del aire (modelo)")

        plt.xlabel("Tiempo (pasos)")
        plt.ylabel("Temperatura (°C)")
        plt.title("Evolución de la temperatura del aire interior")
        plt.legend()
        plt.grid(True)
        plt.show()
    else:
        rmse = np.sqrt((np.array(experimental_specific) - np.array(t_inner)) ** 2).mean()
        print(f"RMSE: {rmse:.4f} °C")
