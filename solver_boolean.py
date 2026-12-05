
import numpy as np


def resolver_termica(dn, dt, profundidad_1, profundidad_2, profundidad_3, k_1, k_2, k_3, c_1, c_2, c_3, rho_1, rho_2, rho_3, h_ext, h_int, t_ext, t_wall_initial, t_air_initial, V_int, A_int, rho_air, c_air, it, rango_temp):

    # Se comprueba si el usuario ha introducido buenos valores

    if dn <= 0 or dt <= 0:
        raise ValueError("El paso espacial y el paso temporal deben ser positivos.")

    if profundidad_1 <= 0 or profundidad_2 <= 0 or profundidad_3 <= 0:
        raise ValueError("Las profundidades de las capas deben ser positivas.")

    if rango_temp < 1:
        raise ValueError("El rango de temperatura debe ser de al menos 1 grado.")

    if V_int <= 0 or A_int <= 0:
        raise ValueError("El volumen y el área deben ser positivos.")

    if rho_air <= 0 or c_air <= 0:
        raise ValueError("Las propiedades del aire deben ser positivas.")

    # Propiedades térmicas

    alpha_1 = k_1 / (c_1 * rho_1)
    alpha_2 = k_2 / (c_2 * rho_2)
    alpha_3 = k_3 / (c_3 * rho_3)
    profundidad = profundidad_1 + profundidad_2 + profundidad_3
    N = int(profundidad / dn) + 1

    # Se utiliza el espaciado real de la malla

    dx = profundidad / (N - 1)
    r_1 = dt * alpha_1 / dx**2
    r_2 = dt * alpha_2 / dx**2
    r_3 = dt * alpha_3 / dx**2

    # Comprobación de estabilidad FTCS

    if max(r_1, r_2, r_3) >= 0.5:
        raise ValueError("El método FTCS no es estable.")

    # Comprobación del paso temporal del aire

    beta = dt * h_int * A_int / (rho_air * c_air * V_int)

    if beta >= 1:
        raise ValueError(
            "El paso temporal es demasiado grande para "
            "la actualización explícita del aire."
        )

    # Temperaturas iniciales

    T = np.full(N, t_wall_initial, dtype=float)
    t_air = t_air_initial

    # Posiciones de las interfaces

    interfaz_1 = profundidad_1 / dx
    interfaz_2 = (profundidad_1 + profundidad_2) / dx

    # Evolución temporal de las temperaturas

    for _ in range(it):

        T_new = T.copy()

        # Condición de Robin(hood) exterior

        T_new[0] = (
            (k_1 / dx) * T[1] + h_ext * t_ext
        ) / (k_1 / dx + h_ext)

        # Se aplica la condición de Robin interior:
        # utiliza la temperatura actual del aire

        T_new[-1] = (
            (k_3 / dx) * T[-2] + h_int * t_air
        ) / (k_3 / dx + h_int)

        # Conducción en las capas

        for j in range(1, N - 1):

            if j < interfaz_1:
                T_new[j] = (T[j] + r_1 * (T[j + 1] - 2 * T[j] + T[j - 1]))

            elif j == round(interfaz_1):
                T_new[j] = (k_1 * T[j - 1] + k_2 * T[j + 1]) / (k_1 + k_2)

            elif j < interfaz_2:
                T_new[j] = (T[j] + r_2 * (T[j + 1] - 2 * T[j] + T[j - 1]))

            elif j == round(interfaz_2):
                T_new[j] = (k_2 * T[j - 1] + k_3 * T[j + 1]) / (k_2 + k_3)

            else:
                T_new[j] = (T[j] + r_3 * (T[j + 1] - 2 * T[j] + T[j - 1]))

        # Verificación de condiciones de confort térmico

        q_int = h_int * A_int * (T_new[-1] - t_air)

        t_air_new = (
            t_air
            + dt * q_int / (rho_air * c_air * V_int)
        )

        if (
            T_new[-1] > t_air_initial + rango_temp
            or T_new[-1] < t_air_initial - rango_temp
            or t_air_new > t_air_initial + rango_temp
            or t_air_new < t_air_initial - rango_temp
        ):
            return False

        # Actualización

        T = T_new
        t_air = t_air_new

    return True
