# Simulador de Cajeros Automáticos

## Propósito

Este ejercicio simula un banco en el que cinco clientes retiran dinero simultáneamente de una misma cuenta compartida, cada uno desde su propio hilo. Es el ejemplo clásico de condición de carrera sobre un recurso compartido y de su solución mediante un cerrojo (`threading.Lock`).

La operación de retiro sigue el patrón verificar-luego-actuar: primero se comprueba que hay saldo suficiente (`if self.saldo >= cantidad`) y después se descuenta (`self.saldo -= cantidad`). El problema es que, sin sincronización, esa secuencia no es atómica: entre la verificación de un hilo y su descuento, otros hilos pueden verificar el mismo saldo y aprobar sus propios retiros. El `time.sleep(0.1)` que simula el procesamiento del banco amplía deliberadamente esa ventana para que el error se manifieste de forma consistente.

El ejercicio se presenta en dos scripts para poder comparar los resultados:

- **`simulador_cajero.py` (sin sincronización):** los retiros usan el método `retirar`, que verifica y descuenta sin ninguna protección.
- **`corregido.py` (con sincronización):** los retiros usan `retirar_lock`, donde la verificación y el descuento se ejecutan dentro de `with self.lock:`, convirtiendo el retiro completo en una operación atómica. El método sin protección se conserva en la clase para facilitar la comparación entre ambas versiones.

Configuración de la simulación: saldo inicial de $1000, 5 clientes concurrentes, 4 retiros por cliente, montos aleatorios entre $50 y $200.

## Ejecución

Requiere Python 3.7 o superior. No usa módulos externos, solo la biblioteca estándar (`threading`, `time`, `random`).

```
python simulador_cajero.py
python corregido.py
```

Al usar montos aleatorios, los valores exactos cambian en cada ejecución; lo que se mantiene constante es el comportamiento: la versión sin lock deja el saldo en negativo y la versión con lock nunca lo permite.

## Salida observada

### Sin lock (`simulador_cajero.py`)

```
 Cliente 2 retiró $102. Saldo restante: $353
 Cliente 0 retiró $160. Saldo restante: $193
 Cliente 1 retiró $69. Saldo restante: $124
 Cliente 4 retiró $200. Saldo restante: $-76
 Cliente 3 retiró $165. Saldo restante: $-241

Saldo final: $-241
```

El banco entregó $241 que no existían. Obsérvese la secuencia: cuando el saldo era $353, varios clientes verificaron fondos casi a la vez y todos aprobaron su retiro; al ejecutarse los descuentos acumulados, el saldo cruzó a negativo. La cuenta quedó sobregirada, algo que la lógica del programa se supone que impide.

### Con lock (`corregido.py`)

```
 Cliente 4 retiró $196. Saldo restante: $52
 Cliente 1 - Fondos insuficientes
 Cliente 2 - Fondos insuficientes

Saldo final: $52
```

Con el cerrojo, cada retiro se procesa de principio a fin sin interferencia. Cuando el saldo ya no alcanza, los retiros se rechazan correctamente y el saldo final nunca es negativo.

## Preguntas de reflexión

### ¿Por qué ocurre la condición de carrera sin el lock?

Porque la verificación del saldo y el descuento son dos pasos separados y los hilos pueden intercalarse entre ellos. Ejemplo con saldo de $100: el cliente A verifica que $100 alcanza para su retiro de $80 y se queda "procesando" (el `sleep`); mientras tanto el cliente B verifica ese mismo saldo de $100, aprueba su retiro de $70 y descuenta; cuando A despierta y descuenta, el saldo queda en $-50. Ambos vieron una foto del saldo que dejó de ser válida antes de actuar sobre ella. Con cinco clientes concurrentes las aprobaciones simultáneas se acumulan y el sobregiro es sistemático.

### ¿Cómo lo resuelve el lock?

El `threading.Lock` garantiza exclusión mutua: solo un hilo puede estar dentro del bloque `with self.lock:` a la vez, y el resto espera su turno. Al envolver la verificación y el descuento en ese bloque, ambos pasos se comportan como una sola operación indivisible: ningún hilo puede verificar el saldo mientras otro está a medio retiro. La consecuencia visible es que toda decisión se toma sobre un saldo vigente, y el invariante del sistema (el saldo nunca es negativo) se cumple siempre.

### ¿Qué costo tiene la sincronización?

El cerrojo serializa la sección crítica: los retiros dejan de procesarse en paralelo y se atienden uno por uno, por lo que se pierde algo de rendimiento y aparece un punto de contención. Es el compromiso habitual de la programación concurrente: se sacrifica paralelismo en la región mínima necesaria a cambio de corrección. Por eso la buena práctica es mantener la sección crítica lo más corta posible, protegiendo únicamente el acceso al dato compartido y no el resto del trabajo del hilo.

### Nota sobre el "saldo teórico esperado"

Ambos scripts imprimen al final un saldo teórico de $-1500, calculado como el saldo inicial menos el retiro promedio ($125, la media de los montos entre $50 y $200) multiplicado por los 20 retiros intentados. No es un valor alcanzable: es una referencia que muestra que los clientes intentan retirar en conjunto ($2500 en promedio) mucho más de lo que hay en la cuenta ($1000), garantizando que la competencia por los fondos ocurra. El comportamiento correcto ante esa demanda excedente es el de la versión con lock: entregar dinero hasta agotar el saldo y rechazar el resto.
