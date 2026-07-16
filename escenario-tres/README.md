# Escenario 3: Eficiencia en Tareas CPU-Bound (Reto del GIL)

## Propósito

Este programa ilustra una limitación específica de CPython: el GIL (Global Interpreter Lock). Para ello ejecuta la misma carga de trabajo intensiva en CPU —construir una lista con la raíz cuadrada de diez millones de números— dos veces con hilos (`threading`) y dos veces con procesos (`multiprocessing`), midiendo el tiempo total de cada estrategia con `time.perf_counter()`.

A diferencia del escenario 2, aquí las tareas no esperan nada: consumen procesador de principio a fin. Este es precisamente el caso en el que los hilos de Python dejan de ofrecer ventaja, y la comparación directa contra procesos lo pone en evidencia.

El flujo del programa es el siguiente:

1. **Fase de hilos:** se lanzan dos hilos que ejecutan `tarea_cpu` con 10,000,000 de iteraciones cada uno y se mide el tiempo hasta que ambos terminan.
2. **Fase de procesos:** se lanzan dos procesos con la misma tarea y se mide de la misma forma.
3. Se imprimen ambos tiempos para su comparación.

Nota sobre el código: el fragmento del documento de la práctica omite `import threading` aunque utiliza `threading.Thread`; en este script se añadió dicho import para que el programa ejecute correctamente.

## Ejecución

Requiere Python 3.7 o superior. No usa módulos externos, solo la biblioteca estándar (`threading`, `multiprocessing`, `time`, `math`).

```
python tareas-cpu-bound.py
```

El bloque `if __name__ == '__main__':` es obligatorio en Windows: `multiprocessing` reimporta el módulo en cada proceso hijo y, sin esa protección, el script intentaría crear procesos de forma recursiva.

## Salida observada

Resultados de tres ejecuciones en la misma máquina (Python 3.12, Windows 11):

```
Tiempo HILOS (CPU-Bound): 6.53 segundos
Tiempo PROCESOS (CPU-Bound): 3.42 segundos
```

| Ejecución | Hilos | Procesos |
|---|---|---|
| 1 | 6.53 s | 3.42 s |
| 2 | 6.64 s | 2.99 s |
| 3 | 7.37 s | 3.76 s |

En todas las ejecuciones los procesos completaron el trabajo en aproximadamente la mitad del tiempo que los hilos.

## Preguntas de reflexión

### Rendimiento: ¿por qué los procesos son notablemente más rápidos que los hilos?

Porque los dos procesos calculan de verdad en paralelo, cada uno en un núcleo del procesador, mientras que los dos hilos se turnan un solo núcleo. Con dos unidades de trabajo idénticas, el tiempo de los hilos equivale aproximadamente a ejecutar las dos tareas en serie, y el de los procesos a ejecutar una sola (la aceleración medida es cercana a 2x, proporcional al número de procesos lanzados). La pequeña diferencia respecto al 2x teórico corresponde al costo de crear los procesos y de que cada uno arranque su propio intérprete.

### Justificación: el papel del GIL

**Hilos:** el GIL (Global Interpreter Lock) de CPython es un candado global que permite que solo un hilo ejecute bytecode de Python a la vez, sin importar cuántos núcleos tenga la máquina. En una tarea CPU-bound como esta, los dos hilos compiten permanentemente por ese candado: el intérprete se lo va cediendo por turnos, de modo que en cada instante solo uno avanza. El resultado es concurrencia (los hilos se alternan) pero no paralelismo (nunca calculan al mismo tiempo), con el agravante del costo extra de los cambios de contexto. Por eso los hilos no son adecuados para el paralelismo puro en tareas de cálculo intensivo.

**Procesos:** cada proceso creado con `multiprocessing` es un intérprete de Python completo e independiente, con su propia memoria y su propia instancia del GIL. Como los GIL no se comparten entre procesos, el sistema operativo puede planificar cada proceso en un núcleo distinto y ambos calculan simultáneamente, logrando un verdadero paralelismo. Ese aislamiento tiene un precio (crear un proceso es más costoso que crear un hilo y compartir datos requiere mecanismos explícitos), pero en tareas CPU-bound el beneficio del paralelismo real supera con claridad ese costo.

### Relación con los demás escenarios

Este escenario cierra el contraste que plantea la práctica: el GIL es el mismo en ambos casos, pero su efecto depende del tipo de carga. En el escenario 2 (I/O-bound) los hilos esperan la mayor parte del tiempo y las operaciones bloqueantes liberan el GIL, por lo que los hilos resultan eficientes. Aquí (CPU-bound) los hilos necesitan el GIL de forma continua para ejecutar, y este se convierte en el cuello de botella. La regla práctica que se deriva es: hilos para tareas de entrada/salida, procesos para tareas de cálculo intensivo.
