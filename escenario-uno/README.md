# Escenario 1: Aislamiento vs. Memoria Compartida

## Propósito

Este programa demuestra la diferencia fundamental entre hilos (`threading`) y procesos (`multiprocessing`) en Python respecto al manejo de memoria: los hilos comparten el espacio de memoria del proceso que los crea, mientras que cada proceso trabaja sobre un espacio de memoria propio y aislado.

El script ejecuta cuatro variantes sobre una misma variable global `contador`: primero las dos que plantea el documento de la práctica (que exhiben el problema) y después las dos soluciones indicadas en la actividad práctica complementaria:

1. **Hilos sin sincronización** (`ejecutar_hilos`): dos hilos ejecutan `contador += 1` cien mil veces cada uno sobre la variable global compartida, sin ninguna protección.
2. **Hilos con Lock** (`ejecutar_hilos_con_lock`): la misma tarea, pero cada incremento se realiza dentro de `with lock:`, de modo que solo un hilo puede modificar el contador a la vez.
3. **Procesos con copia aislada** (`ejecutar_procesos`): dos procesos reciben `contador` como argumento. Al arrancar un proceso, el valor se copia a su espacio de memoria; cada proceso incrementa su copia local y la variable original del padre no se ve afectada.
4. **Procesos compartiendo memoria con Value** (`ejecutar_procesos_con_value`): los procesos reciben un `multiprocessing.Value('i', 0)`, un entero alojado en memoria compartida real entre procesos. Cada incremento se protege con el candado propio del objeto (`with contador_compartido.get_lock():`).

## Ejecución

Requiere Python 3.7 o superior. No usa módulos externos, solo la biblioteca estándar (`threading`, `multiprocessing`, `time`).

```
python aislamiento-memoria-compartida.py
```

Nota: el bloque `if __name__ == '__main__':` es obligatorio en Windows, ya que `multiprocessing` relanza el módulo en cada proceso hijo y sin esa protección se crearían procesos de forma recursiva.

## Salida observada

```
Hilo - Contador final: 100000
Hilo - Contador final: 200000

Resultado de HILOS (Compartido): 200000 (¡Error de Concurrencia!)
Hilo (con lock) - Contador final: 100000
Hilo (con lock) - Contador final: 200000

Resultado de HILOS con LOCK: 200000 (Correcto)

Resultado de PROCESOS (Aislado): 0 (La variable original NO cambió)
Nota: Cada proceso trabajó en su propia copia de 'contador'.

Resultado de PROCESOS con VALUE (Compartido): 200000 (Correcto)
```

Resumen de los cuatro casos:

| Variante | Memoria | Sincronización | Resultado |
|---|---|---|---|
| Hilos sin lock | Compartida | Ninguna | 200,000 (correcto solo por un detalle del intérprete; ver reflexión 1) |
| Hilos con `Lock` | Compartida | `threading.Lock` | 200,000 correcto garantizado |
| Procesos con copia | Aislada | No necesaria | Global queda en 0 (aislamiento) |
| Procesos con `Value` | Compartida explícita | `get_lock()` del `Value` | 200,000 correcto y visible entre procesos |

## Preguntas de reflexión

### 1. Resultado de Hilos

**Conclusión esperada:** el valor final debería ser incorrecto (menor a 200,000), porque ambos hilos leen y modifican la misma variable de memoria simultáneamente sin sincronización. La operación `contador += 1` no es atómica: internamente consiste en leer el valor actual, sumarle uno y guardar el resultado. Si el sistema operativo intercala los hilos entre la lectura y la escritura, un hilo puede sobrescribir el incremento del otro y se pierden operaciones. A esto se le llama condición de carrera (*race condition*).

**Resultado obtenido:** en las pruebas realizadas con Python 3.12 el contador llegó consistentemente a 200,000. Esto no contradice la teoría, sino que se explica por un cambio en el intérprete: a partir de CPython 3.10, el cambio de contexto entre hilos solo puede ocurrir en los saltos hacia atrás de los bucles y en las llamadas a función, nunca en medio de la secuencia leer-sumar-guardar de `contador += 1`. En la práctica, el incremento se ejecuta completo sin interrupción y la condición de carrera de este ejemplo clásico deja de manifestarse. En versiones anteriores de Python (3.9 o menores), donde el intérprete podía ceder el control entre cualquier par de instrucciones de bytecode, el resultado incorrecto sí se observaba con facilidad.

Es importante subrayar que el código sin lock sigue siendo incorrecto desde el punto de vista de la concurrencia: la ausencia del error depende de un detalle de implementación del intérprete, no de una garantía del lenguaje. Basta con que la lectura y la escritura queden separadas por cualquier punto de cambio de contexto (por ejemplo, una llamada a función o una espera de E/S entre leer y escribir) para que las pérdidas de actualizaciones reaparezcan; se comprobó experimentalmente que, al reescribir el incremento en dos pasos con una cesión de turno intermedia, el contador terminó entre 100,000 y 133,500 en lugar de 200,000. Por ello todo acceso de escritura a datos compartidos entre hilos debe protegerse siempre.

**Solución con Lock:** al envolver el incremento en `with lock:`, el cerrojo garantiza exclusión mutua: solo un hilo puede ejecutar el incremento a la vez y el otro espera su turno. El resultado es 200,000 correcto de forma garantizada, en cualquier versión de Python y bajo cualquier intercalado de hilos. Es el mismo mecanismo aplicado en el simulador de cajeros de esta práctica.

### 2. Resultado de Procesos

**Conclusión esperada y obtenida:** la variable global del proceso padre no cambia y permanece en 0. Esto confirma que cada proceso obtiene su propio espacio de memoria aislado. Cuando se pasa `contador` como argumento a `multiprocessing.Process`, el proceso hijo recibe una copia del valor, no una referencia a la variable original; los cien mil incrementos que realiza cada hijo ocurren sobre esa copia local y se pierden cuando el proceso termina.

Este aislamiento tiene dos consecuencias prácticas. La primera es la seguridad: entre procesos no pueden producirse condiciones de carrera sobre variables normales, porque simplemente no existe memoria compartida por defecto. La segunda es el costo de comunicación: si se necesita que los procesos compartan estado, hay que pedirlo explícitamente.

**Solución con Value:** `multiprocessing.Value('i', 0)` reserva un entero en un segmento de memoria compartida real, visible para todos los procesos que lo reciban como argumento. Como esa memoria vuelve a ser compartida, reaparece el riesgo de condición de carrera, y por eso cada incremento se protege con el candado que el propio objeto incorpora (`with contador_compartido.get_lock():`). Con ello los dos procesos suman sobre el mismo contador y el resultado final es 200,000, visible desde el proceso padre. La misma técnica (`Value` más candado) se emplea en la barra de progreso con procesos de esta práctica.

## Conclusión general

| Característica | Hilos (`threading`) | Procesos (`multiprocessing`) |
|---|---|---|
| Memoria | Compartida entre todos los hilos | Aislada por proceso |
| Comunicación | Directa, mediante variables comunes | Requiere `Queue`, `Pipe`, `Value`, etc. |
| Condiciones de carrera | Posibles; exigen sincronización (`Lock`) | Solo si se comparte memoria explícitamente (`Value` con `get_lock()`) |
| Costo de creación | Bajo | Más alto |

Los hilos comparten memoria por defecto, lo que facilita la comunicación pero obliga a sincronizar todo acceso concurrente a datos compartidos. Los procesos están aislados por defecto, lo que elimina las condiciones de carrera a cambio de requerir mecanismos explícitos para intercambiar información; y cuando esos mecanismos reintroducen memoria compartida, también reintroducen la necesidad de sincronización.
