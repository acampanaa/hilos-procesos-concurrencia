# Escenario 2: Eficiencia en Tareas I/O-Bound

## Propósito

Este programa mide la eficiencia de los hilos (`threading`) en tareas limitadas por entrada/salida (I/O-bound), es decir, tareas cuyo tiempo se consume esperando recursos externos (una respuesta de red, la lectura de un archivo, una consulta a base de datos) y no realizando cálculos en el procesador.

Para simularlo, el script lanza cuatro tareas y cada una espera 2 segundos mediante `time.sleep(2)`, que representa la espera de red o disco. Si las tareas se ejecutaran de forma secuencial, el tiempo total sería de 8 segundos (4 tareas × 2 segundos). El objetivo es comprobar que, al ejecutarlas en hilos concurrentes, el tiempo total se reduce a aproximadamente 2 segundos, porque las cuatro esperas transcurren en paralelo.

El flujo del programa es el siguiente:

1. Se registra el tiempo de inicio con `time.perf_counter()`, un reloj de alta resolución adecuado para medir intervalos.
2. Se crea y arranca un hilo por cada tarea; cada hilo ejecuta `tarea_io`, que imprime el inicio, espera 2 segundos y anuncia su finalización.
3. El hilo principal espera a que todos terminen con `join()`.
4. Se calcula e imprime el tiempo total transcurrido.

## Ejecución

Requiere Python 3.7 o superior. No usa módulos externos, solo la biblioteca estándar (`threading`, `time`).

```
python tareas-io-bound.py
```

## Salida observada

```
Tarea 1: Iniciando I/O...
Tarea 2: Iniciando I/O...
Tarea 3: Iniciando I/O...
Tarea 4: Iniciando I/O...
Tarea 1: I/O completada.
Tarea 2: I/O completada.
Tarea 3: I/O completada.
Tarea 4: I/O completada.

Tiempo total (HILOS en I/O): 2.00 segundos
```

El resultado fue consistente en varias ejecuciones: 2.00 segundos en todas. El orden de la salida es en sí mismo una evidencia de la concurrencia: las cuatro tareas anuncian su inicio antes de que ninguna termine, lo que confirma que las esperas transcurren simultáneamente y no una tras otra.

## Preguntas de reflexión

### Rendimiento: ¿por qué el tiempo total es cercano a 2.0 segundos y no 8?

Porque las cuatro esperas ocurren al mismo tiempo. El tiempo total del programa queda determinado por la espera más larga (2 segundos) más un costo mínimo de creación y coordinación de los hilos, y no por la suma de todas las esperas. La medición obtenida (2.00 segundos) coincide con el valor esperado: la mejora respecto a la ejecución secuencial es de 4x, proporcional al número de tareas concurrentes.

### Justificación: ¿por qué los hilos son eficientes en tareas de E/S?

Mientras un hilo está bloqueado esperando (en este caso dentro de `time.sleep(2)`, y en un caso real esperando una respuesta de red o de disco), no necesita el procesador. El sistema operativo aprovecha esa espera para ceder la CPU al siguiente hilo, que inicia su propia espera, y así sucesivamente. De este modo las cuatro esperas se solapan casi por completo.

Cabe destacar el papel del GIL (Global Interpreter Lock) de Python en este escenario. El GIL impide que dos hilos ejecuten bytecode de Python simultáneamente, lo que limita a los hilos en tareas de cálculo intensivo (como se comprueba en el escenario 3). Sin embargo, en tareas de E/S el GIL no es un obstáculo: las operaciones bloqueantes como `time.sleep()`, la lectura de sockets o el acceso a archivos liberan el GIL mientras esperan. Por eso los cuatro hilos pueden estar esperando a la vez sin estorbarse: el GIL solo se disputa cuando hay código Python ejecutándose en la CPU, no durante las esperas.

En conclusión, como estas tareas no usan intensivamente la CPU, los hilos resultan un mecanismo ligero y muy eficiente para la concurrencia en cargas de entrada/salida: son baratos de crear, comparten memoria sin necesidad de mecanismos de comunicación adicionales y permiten solapar todas las esperas. Este es el caso de uso ideal de `threading`, en contraste con las tareas CPU-bound, donde la herramienta adecuada es `multiprocessing`.
