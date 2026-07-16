import multiprocessing
import time


def trabajar(progreso, lock, total):
    for _ in range(total):
        time.sleep(0.01)        # simula trabajo (I/O o cálculo)
        with lock:
            progreso.value += 1


def mostrar_barra(progreso, lock, total):
    while True:
        with lock:
            actual = progreso.value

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

    progreso = multiprocessing.Value("i", 0)   # entero compartido, inicia en 0
    lock = multiprocessing.Lock()

    proc_trabajo = multiprocessing.Process(target=trabajar,      args=(progreso, lock, TOTAL))
    proc_barra = multiprocessing.Process(target=mostrar_barra, args=(progreso, lock, TOTAL))

    proc_trabajo.start()
    proc_barra.start()

    proc_trabajo.join()
    proc_barra.join()
