import multiprocessing
import threading
import time

# Variable Global
contador = 0
lock = threading.Lock() # cerrojo para la versión sincronizada de hilos

def incrementar_con_hilo():
    global contador
    for _ in range(100000):
        contador += 1
    print(f"Hilo - Contador final: {contador}")

def ejecutar_hilos():
    global contador
    contador = 0 # Reiniciar
    t1 = threading.Thread(target=incrementar_con_hilo)
    t2 = threading.Thread(target=incrementar_con_hilo)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"\nResultado de HILOS (Compartido): {contador} (¡Error de Concurrencia!)")

# --- Solución para hilos (usando Lock) ---

def incrementar_con_hilo_lock():
    global contador
    for _ in range(100000):
        with lock: # <- SOLUCIÓN: solo un hilo puede incrementar a la vez
            contador += 1
    print(f"Hilo (con lock) - Contador final: {contador}")

def ejecutar_hilos_con_lock():
    global contador
    contador = 0 # Reiniciar
    t1 = threading.Thread(target=incrementar_con_hilo_lock)
    t2 = threading.Thread(target=incrementar_con_hilo_lock)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print(f"\nResultado de HILOS con LOCK: {contador} (Correcto)")

# ---

def incrementar_con_proceso(contador_local):
    # La variable local es una COPIA, no la global
    for _ in range(100000):
        contador_local += 1
    # print(f"Proceso - Contador final (local): {contador_local}") 
    # Para el ejercicio, solo devolveremos el resultado para demostrar el aislamiento.
    return contador_local

def ejecutar_procesos():
    global contador
    contador = 0 # La variable global NO será afectada
    
    # Pool para gestionar los procesos (simplemente los iniciamos)
    p1 = multiprocessing.Process(target=incrementar_con_proceso, args=(contador,))
    p2 = multiprocessing.Process(target=incrementar_con_proceso, args=(contador,))
    
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    
    print(f"\nResultado de PROCESOS (Aislado): {contador} (La variable original NO cambió)")
    print("Nota: Cada proceso trabajó en su propia copia de 'contador'.")

# --- Solución para procesos (compartiendo memoria con Value) ---

def incrementar_con_proceso_value(contador_compartido):
    # 'Value' vive en memoria compartida: todos los procesos ven el mismo entero
    for _ in range(100000):
        with contador_compartido.get_lock(): # <- SOLUCIÓN: acceso sincronizado
            contador_compartido.value += 1

def ejecutar_procesos_con_value():
    contador_compartido = multiprocessing.Value('i', 0) # entero compartido entre procesos

    p1 = multiprocessing.Process(target=incrementar_con_proceso_value, args=(contador_compartido,))
    p2 = multiprocessing.Process(target=incrementar_con_proceso_value, args=(contador_compartido,))

    p1.start()
    p2.start()
    p1.join()
    p2.join()

    print(f"\nResultado de PROCESOS con VALUE (Compartido): {contador_compartido.value} (Correcto)")


if __name__ == '__main__':
    ejecutar_hilos()
    ejecutar_hilos_con_lock()
    ejecutar_procesos()
    ejecutar_procesos_con_value()
