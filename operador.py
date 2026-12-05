import csv
import math
import optimizador
import solver_boolean       

# Leer los datos

with open('materiales.csv', 'r') as file:
    reader = csv.DictReader(file)
    rows = list(reader)

# Creación de arrays y clasificación para los materiales según su nivel de capa

interna = []
middle = []
externa = []

for i in range(len(rows)):

    if rows[i]['Capa'] == 'I':
        interna.append(rows[i])
    
    elif rows[i]['Capa'] == 'M':
        middle.append(rows[i])
    
    elif rows[i]['Capa'] == 'E':
        externa.append(rows[i])
    
    elif rows[i]['Capa'] == 'M/I':
        middle.append(rows[i])
        interna.append(rows[i])
    
    elif rows[i]['Capa'] == 'M/E':
        middle.append(rows[i])
        externa.append(rows[i])

# Recopilación de datos necesarios para la optimización y establecimiento de la geometría

h_ext = float(input("Coeficiente de convección exterior: "))
h_int = float(input("Coeficiente de convección interior: "))
t_ext = float(input("Temperatura del entorno (en Kelvin): "))
t_int = float(input("Temperatura de la capa interna (en Kelvin): "))
tct = float(input("Tiempo de comfort térmico"))
rango_temp = float(input("Rango de variación para temperatura de comfort (mínimo 1 grado): "))
if h_ext <= 0 or h_int <= 0:
    print("Los coeficientes de convección deben ser positivos.")
    exit()
if rango_temp < 1:
    print("El rango de variación debe ser de al menos 1 grado.")
    exit()
if tct <= 0:
    print("El tiempo de comfort térmico debe ser positivo.")
    exit()
profundidad_1 = float(input("Profundidad de la capa externa (en metros): "))
profundidad_2 = float(input("Profundidad de la capa media (en metros): "))
profundidad_3 = float(input("Profundidad de la capa interna (en metros): "))
if profundidad_1 <= 0 or profundidad_2 <= 0 or profundidad_3 <= 0:
    print("Las profundidades de las capas deben ser positivas.")
    exit()
rho_air = 1.2
c_air = 1005
longitud = float(input("Longitud de la estructura (en metros): "))
altura = float(input("Altura de la estructura (en metros): "))
anchura = float(input("Anchura de la estructura (en metros): "))
espesor_total = profundidad_1 + profundidad_2 + profundidad_3
longitud_interior = longitud - 2 * espesor_total
altura_interior = altura - 2 * espesor_total
anchura_interior = anchura - 2 * espesor_total
if longitud_interior <= 0 or altura_interior <= 0 or anchura_interior <= 0:
    print("Las dimensiones interiores deben ser positivas.")
    exit()
V_int = longitud_interior * altura_interior * anchura_interior
A_int = 2 * (
    longitud_interior * altura_interior
    + longitud_interior * anchura_interior
    + altura_interior * anchura_interior
)
t_air_initial = float(input("Temperatura inicial del aire (en Kelvin): "))

# Cálculo de los coeficientes convectivos


# Determinación de materiales que cumplen con el tct (tiempo de comfort térmico)

comb_cumplen = []
for i in interna:
    for e in externa:
        for m in middle: 
            
            # Definición de variables y establecimiento de la condición de estabilidad

            dn = 0.002
            k_1 = float(e['k'])
            c_1 = float(e['c'])
            rho_1 = float(e['rho'])
            alpha_1 = k_1 / (c_1 * rho_1)
            k_2 = float(m['k'])
            c_2 = float(m['c'])
            rho_2 = float(m['rho'])
            alpha_2 = k_2 / (c_2 * rho_2)
            k_3 = float(i['k'])
            c_3 = float(i['c'])
            rho_3 = float(i['rho'])
            alpha_3 = k_3 / (c_3 * rho_3)
            max_alpha = max(alpha_1, alpha_2, alpha_3)
            dt = 0.48 * dn**2 / max_alpha
            it = math.ceil(tct/dt)

            # Llamada al solver y determinación de cumplimiento con el tct

            try:
                cumple = solver_boolean.resolver_termica(dn, dt, profundidad_1, profundidad_2, profundidad_3, k_1, k_2, k_3, c_1, c_2, c_3, rho_1, rho_2, rho_3, h_ext, h_int, t_ext, t_int, t_air_initial, V_int, A_int, rho_air, c_air, it, rango_temp)
            except (ValueError, ZeroDivisionError):
                cumple = False

            if cumple:
                comb_cumplen.append((e, m, i))

# Llamar a optimizador.py

optimizador.optimizar(comb_cumplen, profundidad_1, profundidad_2, profundidad_3)