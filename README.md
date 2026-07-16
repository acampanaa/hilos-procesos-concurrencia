# Práctica de Concurrencia en Python: Procesos e Hilos

Práctica de laboratorio sobre los conceptos fundamentales de concurrencia en Python: diferencias entre procesos e hilos, condiciones de carrera y su solución mediante cerrojos, impacto del GIL en el rendimiento, y construcción de una barra de progreso concurrente.

## Requisitos

- Python 3.7 o superior (probado con Python 3.12 en Windows 11).
- No se necesitan módulos externos: todos los programas usan únicamente la biblioteca estándar (`threading`, `multiprocessing`, `time`, `math`, `random`).

## Estructura del repositorio

```
actividad-1/
├── simulador-cajero/      Parte 1: condición de carrera y solución con Lock
├── escenario-uno/         Parte 2: aislamiento de procesos vs. memoria compartida de hilos
├── escenario-dos/         Parte 3: eficiencia de hilos en tareas I/O-bound
├── escenario-tres/        Parte 4: limitación del GIL en tareas CPU-bound
└── barra-progreso/        Parte 5: barra de progreso concurrente (hilos y procesos)
```

Cada carpeta contiene su propio `README.md` con la explicación detallada del programa, las instrucciones de ejecución, la salida observada y las respuestas a las preguntas de reflexión. A continuación se resume cada ejercicio.

## 1. Simulador de cajeros automáticos (`simulador-cajero/`)

Cinco clientes retiran dinero simultáneamente de una cuenta compartida, cada uno desde su propio hilo. El retiro sigue el patrón verificar-luego-actuar (comprobar saldo y luego descontar), que sin sincronización no es atómico.

- `simulador_cajero.py` — versión **sin lock**: varios hilos verifican el mismo saldo a la vez, todos aprueban su retiro y la cuenta queda sobregirada (en la ejecución de referencia el saldo terminó en **$-241**).
- `corregido.py` — versión **con lock**: la verificación y el descuento se ejecutan dentro de `with self.lock:`, el retiro completo se vuelve atómico y el saldo nunca es negativo.

```
python simulador-cajero/simulador_cajero.py
python simulador-cajero/corregido.py
```

Detalle: [simulador-cajero/README.md](simulador-cajero/README.md)

## 2. Escenario 1: Aislamiento vs. memoria compartida (`escenario-uno/`)

Se modifica una misma variable global `contador` desde hilos y desde procesos, en cuatro variantes que van del problema a la solución:

| Variante | Resultado |
|---|---|
| Hilos sin sincronización | Condición de carrera (valor incorrecto en teoría; ver nota sobre Python 3.10+ en el README del escenario) |
| Hilos con `threading.Lock` | 200,000 correcto garantizado |
| Procesos con copia aislada | La variable global queda en 0: cada proceso trabaja sobre su propia copia |
| Procesos con `multiprocessing.Value` | 200,000 en memoria compartida real, sincronizada con `get_lock()` |

La conclusión central: los hilos comparten memoria por defecto (cómodo pero exige sincronizar), los procesos aíslan por defecto (seguro pero exige mecanismos explícitos para compartir).

```
python escenario-uno/aislamiento-memoria-compartida.py
```

Detalle: [escenario-uno/README.md](escenario-uno/README.md)

## 3. Escenario 2: Eficiencia en tareas I/O-bound (`escenario-dos/`)

Cuatro tareas simulan una espera de red o disco de 2 segundos cada una (`time.sleep(2)`) y se ejecutan en hilos concurrentes. En lugar de los 8 segundos que tomaría la ejecución secuencial, el tiempo total medido fue de **2.00 segundos**: las cuatro esperas transcurren en paralelo porque las operaciones bloqueantes liberan el GIL mientras esperan. Es el caso de uso ideal de los hilos en Python.

```
python escenario-dos/tareas-io-bound.py
```

Detalle: [escenario-dos/README.md](escenario-dos/README.md)

## 4. Escenario 3: Eficiencia en tareas CPU-bound, el reto del GIL (`escenario-tres/`)

La misma carga de cálculo intensivo (diez millones de raíces cuadradas por trabajador) se ejecuta con dos hilos y luego con dos procesos. Resultados medidos: hilos **6.5–7.4 s**, procesos **3.0–3.8 s** (aceleración cercana a 2x). El GIL impide que dos hilos ejecuten bytecode de Python a la vez, así que los hilos se turnan un solo núcleo; cada proceso, en cambio, tiene su propio intérprete y su propio GIL, y calcula en un núcleo distinto logrando paralelismo real.

Regla práctica que se deriva de los escenarios 2 y 3: **hilos para E/S, procesos para cálculo intensivo**.

```
python escenario-tres/tareas-cpu-bound.py
```

Detalle: [escenario-tres/README.md](escenario-tres/README.md)

## 5. Barra de progreso concurrente (`barra-progreso/`)

Aplicación visual que integra los conceptos anteriores: un trabajador ejecuta 50 unidades de trabajo mientras un monitor concurrente redibuja en tiempo real una barra de avance en la terminal (retorno de carro `\r` y `flush=True`), mostrando conteo y porcentaje hasta llegar al 100%.

- `thread_progress_bar.py` — con hilos: el progreso es una variable global protegida por `threading.Lock`.
- `process_progress_bar.py` — con procesos: el progreso vive en un `multiprocessing.Value` (memoria compartida explícita) protegido por un `multiprocessing.Lock`.

```
python barra-progreso/thread_progress_bar.py
python barra-progreso/process_progress_bar.py
```

Detalle: [barra-progreso/README.md](barra-progreso/README.md)

## Conclusiones generales

| Aspecto | Hilos (`threading`) | Procesos (`multiprocessing`) |
|---|---|---|
| Memoria | Compartida entre todos los hilos | Aislada por proceso |
| Comunicación | Directa, mediante variables comunes | Explícita: `Value`, `Queue`, `Pipe` |
| Condiciones de carrera | Posibles; exigen `Lock` | Solo al compartir memoria explícitamente |
| Efecto del GIL | Impide el paralelismo en CPU | No aplica: un GIL por proceso |
| Costo de creación | Bajo | Más alto |
| Uso recomendado | Tareas I/O-bound | Tareas CPU-bound |

La práctica demuestra de forma experimental que ni los hilos ni los procesos son universalmente mejores: la elección depende del tipo de carga (esperar vs. calcular) y del compromiso entre la comodidad de compartir memoria y la seguridad del aislamiento. En ambos modelos, todo acceso concurrente a estado compartido debe sincronizarse; el simulador de cajeros muestra el costo de no hacerlo y la barra de progreso muestra el patrón correcto aplicado en ambos mundos.
