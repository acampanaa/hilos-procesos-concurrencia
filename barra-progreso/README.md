# Barra de Progreso Concurrente

## Propósito

Este ejercicio integra los conceptos de toda la práctica en una aplicación visual: una barra de progreso que avanza en tiempo real mientras otro trabajador ejecuta las tareas. El problema se resuelve dos veces, con hilos y con procesos, para contrastar cómo cambia el manejo del estado compartido en cada modelo.

La estructura es la misma en ambas versiones y consta de dos trabajadores concurrentes:

- **Trabajador (`trabajar`)**: ejecuta 50 unidades de trabajo simulado (`time.sleep(0.01)` cada una) y, al completar cada unidad, incrementa un contador de progreso compartido.
- **Monitor (`mostrar_barra`)**: en paralelo, lee el contador cada 0.05 segundos y redibuja la barra en la misma línea de la terminal (usando el retorno de carro `\r` y `flush=True`), mostrando el avance, el conteo y el porcentaje. Termina cuando el progreso alcanza el total.

Como ambos trabajadores acceden al mismo contador a la vez (uno escribe, otro lee), el acceso se protege con un `Lock`, aplicando la misma lección del simulador de cajeros.

## Versión con hilos: `thread_progress_bar.py`

El progreso es una variable global. Al compartir los hilos el espacio de memoria del proceso, tanto el trabajador como el monitor ven la misma variable directamente; basta un `threading.Lock` para sincronizar el acceso.

```
python thread_progress_bar.py
```

## Versión con procesos: `process_progress_bar.py`

Aquí una variable global no funcionaría: como demostró el escenario 1, cada proceso recibe una copia aislada de la memoria, de modo que el monitor nunca vería los incrementos del trabajador. Se usan en su lugar los mecanismos explícitos de memoria compartida de `multiprocessing`:

- `multiprocessing.Value("i", 0)`: un entero alojado en memoria compartida entre procesos, accesible mediante `.value`.
- `multiprocessing.Lock()`: un candado válido entre procesos que se pasa como argumento a ambos.

```
python process_progress_bar.py
```

## Salida observada

La barra se redibuja sobre sí misma en una sola línea; su estado a mitad de ejecución y al finalizar se ve así:

```
[###############---------------] 26/50 (52%)
[##############################] 50/50 (100%)
```

Ambas versiones se ejecutaron correctamente, con la barra avanzando en tiempo real hasta el 100%.

## Preguntas de reflexión

### ¿Por qué se necesita un Lock si solo un trabajador escribe?

Aunque solo el trabajador modifica el contador, el monitor lo lee mientras tanto. El candado garantiza que cada lectura observe un valor consistente y no un estado intermedio de la escritura. En este caso concreto (un entero, un solo escritor) el riesgo real es bajo, pero el patrón lectura y escritura protegidas por candado es la práctica correcta y se vuelve indispensable en cuanto hay más de un escritor, como se comprobó en el simulador de cajeros.

### ¿Qué cambia entre la versión de hilos y la de procesos?

La lógica es idéntica; lo que cambia es el mecanismo para compartir el estado. Con hilos, la memoria compartida es gratuita: una variable global y un `threading.Lock` bastan. Con procesos, el aislamiento de memoria obliga a pedir explícitamente un segmento compartido (`multiprocessing.Value`) y un candado interproceso (`multiprocessing.Lock`), y a pasarlos como argumentos a cada proceso. Este contraste resume el escenario 1 aplicado a un caso práctico: los hilos comparten por defecto (cómodo pero arriesgado), los procesos aíslan por defecto (seguro pero con comunicación explícita).

### ¿Por qué la barra se actualiza en tiempo real?

Porque el dibujo no ocurre al final del trabajo sino en un trabajador concurrente dedicado, que muestrea el progreso periódicamente mientras el trabajo avanza. La escritura con `\r` retrocede el cursor al inicio de la línea y `flush=True` fuerza la salida inmediata a la terminal sin esperar al buffer, de modo que cada actualización sobrescribe la anterior y produce el efecto de animación.
