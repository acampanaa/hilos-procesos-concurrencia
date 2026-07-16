import threading
import time

progreso = 0
lock = threading.Lock()

def trabajar(total):
    global progreso
    for _ in range(total):
        time.sleep(0.01)          # simula trabajo (I/O o cálculo)
        with lock:
            progreso += 1

def mostrar_barra(total):
    while True:
        with lock:
            actual = progreso

        porcentaje = actual / total
        lleno = int(porcentaje * 30)
        barra = "#" * lleno + "-" * (30 - lleno)
        print(f"\r[{barra}] {actual}/{total} ({porcentaje:.0%})", end="", flush=True)

        if actual >= total:
            print()   # salto de línea al terminar
            break
        time.sleep(0.05)

if __name__ == "__main__":
    TOTAL = 50

    hilo_trabajo = threading.Thread(target=trabajar,      args=(TOTAL,))
    hilo_barra = threading.Thread(target=mostrar_barra, args=(TOTAL,))

    hilo_trabajo.start()
    hilo_barra.start()

    hilo_trabajo.join()
    hilo_barra.join()