# Milagro Verde: mini-app de producción y pedidos

Registra pedidos, planifica tandas de producción (1 tanda = 20 botellas = 9,5 L), calcula la lista de compras y el costo, y lleva la trazabilidad por lote: qué lote recibió cada cliente y cuándo vence.

Los parámetros (receta, precios, tiempos por etapa, vida útil de 3 días y alerta de 1 día) están en `config.py`. Salen del Excel del proyecto. Los tiempos y la vida útil son supuestos del grupo.

## 1. Instalación

Requiere Python 3 y Flask.

    pip install flask

## 2. Ponerla en marcha

### Opción A: base vacía (uso normal)

    python app.py

Abrir http://127.0.0.1:5000 en el navegador.

### Opción B: con los datos de prueba (10 pedidos ficticios, 90 botellas)

Cargar los datos:

    python seed_prueba.py               # solo los pedidos, todos pendientes
    python seed_prueba.py --completo    # además planifica y entrega todo

Iniciar la app apuntando a la base de prueba:

    # Linux / Mac
    MILAGRO_DB=milagro_prueba.db python app.py

    # Windows PowerShell
    $env:MILAGRO_DB="milagro_prueba.db"; python app.py

Para repetir la prueba desde cero, borrar el archivo `milagro_prueba.db` y volver a cargar los datos.

| Comando | Cuándo usarlo |
|---|---|
| `python seed_prueba.py` | Tarea A de la prueba medible y para practicar el flujo completo |
| `python seed_prueba.py --completo` | Tarea B (trazabilidad) y para mostrar la app ya con entregas |

## 3. Flujo de trabajo

1. **Pedidos.** Registrar el cliente y la cantidad de botellas. Cada pedido queda pendiente.
2. **Planificar.** La app suma las botellas pendientes y calcula las tandas, el tiempo total, el costo y la lista de compras. Al confirmar, crea los lotes con un código como `L-20261130-01`.
3. **Lotes.** Cada lote muestra su fecha de elaboración, su vencimiento (3 días después) y las botellas que quedan. Desde aquí se pueden descartar botellas (por ejemplo, dañadas) e imprimir la etiqueta del lote.
4. **Entregar un pedido** (desde Pedidos). La app descuenta las botellas de los lotes más antiguos primero (FIFO) y guarda de qué lote salió cada una. Si el stock no alcanza, no entrega y avisa.
5. **Tablero** (pantalla inicial). Resume los pedidos pendientes, el stock disponible y los lotes por vencer (1 día o menos) o vencidos.

### Trazabilidad

Si un cliente reporta un problema, se busca su pedido y ahí aparecen los lotes de los que recibió botellas, con sus fechas de vencimiento.

## 4. Pruebas automáticas

    python -m unittest

Las pruebas comprueban los cálculos contra el Excel (insumos por tanda, costo por botella, minutos por tanda), el reparto FIFO, el flujo completo de pedidos a entregas y las validaciones.

## 5. Respuesta de referencia con los datos de prueba

Con los 10 pedidos (90 botellas): 5 tandas, 100 botellas a producir, 850 minutos y un costo de Bs 1.801,60.

Esta referencia sirve para la prueba medible. El protocolo completo está en `Protocolo_Prueba_Medible.docx`.

## 6. Archivos

| Archivo | Contenido |
|---|---|
| `app.py` | Aplicación Flask y base de datos SQLite |
| `calculos.py` | Cálculos de tandas, compras, costos, vencimientos y FIFO |
| `config.py` | Receta, precios, etapas y parámetros |
| `seed_prueba.py` | Carga de los datos de prueba |
| `templates/` | Pantallas HTML |
| `test_calculos.py`, `test_app.py` | Pruebas automáticas |

## 7. Alcance y limitaciones

- Es un prototipo funcional para validar el cálculo y la trazabilidad. No gestiona usuarios ni pagos.
- Los 10 pedidos de prueba son datos ficticios.
- En el desarrollo de este prototipo se usó una herramienta de IA (Claude). Debe declararse en el informe.
