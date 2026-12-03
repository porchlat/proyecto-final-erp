
<p align="center">
  <img src="docs/banner-autocore.png" alt="AutoCore ERP" width="100%">
</p>

<h1 align="center">AutoCore ERP</h1>

<p align="center">
  Sistema integral de gestión para talleres automotrices
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Django-164B80?style=for-the-badge&logo=django&logoColor=white">
  <img src="https://img.shields.io/badge/MongoDB-0077B6?style=for-the-badge&logo=mongodb&logoColor=white">
</p>

---

## Información del proyecto

| Información | Detalle |
| --- | --- |
| Empresa | NexaTech Solutions |
| Universidad | Pontificia Universidad Católica del Ecuador |
| Asignatura | Fundamentos de Sistemas de Información |
| Docente | Mgtr. Sebastián Felipe Tamayo Proaño |
| Fecha de entrega | 11 de diciembre de 2026 - 09h00 |

### Integrantes

- Diego Terán
- Carlos Chalparizan
- Dario Franco

## Descripción del proyecto

AutoCore ERP es un sistema de gestión empresarial desarrollado para talleres automotrices, cuyo objetivo es integrar las áreas de servicios, inventario, compras y gestión financiera mediante una misma base de datos MongoDB.

El sistema permite que, al registrar un repuesto utilizado en una orden de trabajo, se actualice automáticamente el inventario y se incorpore su valor al costo de la reparación. Esta información se utiliza posteriormente para la facturación, la generación de reportes gerenciales y el análisis de compras.

## Tabla de contenido

1. [Alcance](#1-alcance)
2. [Análisis del sistema de información](#2-análisis-del-sistema-de-información)
3. [Modelo BPMN](#3-modelo-bpmn)
4. [Modelo de datos](#4-modelo-de-datos)
5. [Instrucciones de ejecución](#5-instrucciones-de-ejecución)
6. [Datos de prueba, caso válido y excepción](#6-datos-de-prueba-caso-válido-y-excepción)
7. [Registro del equipo](#7-registro-del-equipo)

---
## 1. Alcance

**Empresa.** Taller automotriz que da mantenimiento y reparación a vehículos particulares y de flotas. Compra repuestos a importadores y distribuidores, los instala en las reparaciones y cobra repuestos más mano de obra.

**Módulos que se entregan funcionando**

| Módulo | Área | Operaciones |
| --- | --- | --- |
| Gestión de servicios | Operativa | Registrar clientes, vehículos y mecánicos; abrir órdenes de trabajo; registrar repuestos usados; finalizar la reparación con su mano de obra |
| Inventario y compras | Bodega / Compras | Catálogo de repuestos con stock y stock mínimo; movimientos de inventario; compras a proveedores |
| Gestión financiera | Financiera | Facturar la orden finalizada con IVA 15 %; registrar el pago |
| Reportes gerenciales (MIS) | Gerencia | Dos indicadores calculados con las transacciones del ERP |
| Apoyo a decisiones (DSS) | Gerencia / Compras | Comparar proveedores para reabastecer un repuesto y generar la compra recomendada |

*Fuera del alcance del prototipo (propuestos en la definición del grupo):* administración de empleados, roles y permisos de acceso.

**Flujo integrado (TPS).** Al registrar un repuesto en una orden de trabajo (*Servicios*):

1. se valida que la orden esté abierta, que la cantidad sea mayor que cero y que haya stock;
2. se descuenta el stock del repuesto y se crea un `MovimientoInventario` de salida enlazado a ese uso (*Inventario*);
3. el costo se suma a la orden y, al facturar, pasa a la factura con su IVA (*Financiero*).

**Datos compartidos entre módulos:** `Producto` (repuesto: stock, precio, mínimo), `OrdenTrabajo`, `RepuestoUsado`, `MovimientoInventario` y `Factura`.

**Indicadores (MIS)**

| Indicador | Fórmula | Período | Pregunta de gestión |
| --- | --- | --- | --- |
| Ingresos facturados por semana | Σ `Factura.total` de cada semana; variación % = (semana actual − anterior) ÷ anterior × 100 | Últimas 4 semanas | ¿Los ingresos del taller suben o bajan semana a semana? |
| % de repuestos bajo stock mínimo | Repuestos con `stock < stock_minimo` ÷ total de repuestos × 100 | Al momento de la consulta | ¿Qué tan expuesto está el taller a detener reparaciones por falta de repuestos? |

**Decisión que se demuestra (DSS).** *¿A qué proveedor conviene comprar para reabastecer un repuesto?*

- **Alternativas:** las ofertas registradas de cada proveedor (costo unitario, días de entrega, pedido mínimo).
- **Datos del ERP:** consumo semanal = unidades usadas en órdenes de trabajo en las últimas 4 semanas ÷ 4; stock actual y stock mínimo.
- **Restricciones:** presupuesto disponible y plazo máximo de entrega.
- **Cantidad a pedir:** ⌈consumo × semanas a cubrir⌉ + stock mínimo − stock actual (respetando el pedido mínimo del proveedor).
- **Regla:** entre las alternativas que cumplen las restricciones, la de menor costo total; si empatan, la que llega antes.
- **Supuesto que se varía:** el consumo (por defecto +20 %). La pantalla compara el escenario base con el modificado e indica si la recomendación cambia.

## 2. Análisis del sistema de información

*(Equipo: revisen y ajusten este borrador.)*

**Problema.** En el taller, recepción, mecánicos, bodega y caja trabajan con registros separados: no se sabe en qué estado está cada vehículo, el inventario de repuestos no coincide con la bodega porque los repuestos instalados no se descuentan a tiempo, y la factura se arma a mano sumando repuestos y mano de obra, con errores y repuestos que no se cobran.

**Quiénes intervienen y qué información necesitan**

| Actor | Para operar | Para supervisar / decidir |
| --- | --- | --- |
| Recepcionista | Datos del cliente y del vehículo; órdenes abiertas | Órdenes finalizadas pendientes de facturar |
| Mecánico | Orden asignada, trabajo solicitado, stock del repuesto que necesita | — |
| Bodeguero | Salidas por orden de trabajo y entradas por compra | Repuestos bajo stock mínimo |
| Cajero | Detalle de repuestos y mano de obra de la orden | Facturas pendientes de pago |
| Gerente | — | Ingresos semanales, exposición a falta de repuestos, comparación de proveedores |

**Por qué es un ERP.** Servicios, Inventario y Finanzas comparten una única base de datos: el mismo registro de repuesto usado descuenta el inventario, carga el costo a la orden y llega a la factura sin digitarlo dos veces. Sobre esas transacciones se calculan los reportes gerenciales y el apoyo a decisiones.

**Recorrido de un dato.** Dos galones de aceite usados en la orden de un Toyota Hilux:

1. **TPS:** el mecánico los registra en la OT; el stock baja de 16 a 14 y queda un movimiento de salida con el enlace a la OT. Al finalizar (mano de obra $15) y facturar, la factura suma $57 de repuestos + $15 + IVA = $82,80.
2. **MIS:** los $82,80 entran en los ingresos de la semana actual; si el aceite queda bajo su mínimo (20), entra al % de repuestos bajo mínimo.
3. **DSS:** los 2 galones suben el consumo semanal del aceite, lo que aumenta la cantidad a pedir y puede cambiar qué proveedor cabe en el presupuesto.

**Efecto comprobado en el prototipo:** el stock baja en Inventario en el momento en que se registra el repuesto, el movimiento muestra la OT de origen, la factura toma los valores de la orden y el panel recalcula los indicadores.
**Medición del impacto en la empresa:** comparar, antes y después del ERP, (a) la diferencia entre el stock del sistema y el conteo físico de bodega y (b) el tiempo desde que se finaliza la reparación hasta que se emite la factura.

## 3. Modelo BPMN

Proceso *Reparación con uso de repuestos y facturación* en notación BPMN 2.0. Archivo editable: [`docs/proceso_reparacion.bpmn`](docs/proceso_reparacion.bpmn) (se abre en [bpmn.io](https://demo.bpmn.io) o Camunda Modeler).

![Modelo BPMN del proceso de reparación](docs/proceso_reparacion.png)

- **Responsables (carriles):** Cliente, Recepción, Mecánico, Sistema AutoCore ERP, Bodega / Compras y Caja.
- **Decisiones:** *¿Stock suficiente?* al registrar el repuesto y *¿Stock bajo el mínimo?* después de descontarlo.
- **Ruta de excepción:** si no hay stock, el ERP rechaza el registro sin modificar el inventario, Bodega hace una compra urgente con apoyo del DSS y el mecánico vuelve a registrar el repuesto.
- **Ruta paralela:** tras descontar el stock, la reparación sigue mientras Bodega evalúa el reabastecimiento si el repuesto quedó bajo el mínimo.

## 4. Modelo de datos

Cada documento de MongoDB usa un `ObjectId` como identificador (`id`). Las referencias (`orden_id`, `producto_id`, `repuesto_usado_id`, …) son las que comparten los datos entre módulos.

```mermaid
erDiagram
    CLIENTE ||--o{ VEHICULO : posee
    VEHICULO ||--o{ ORDEN_TRABAJO : ingresa
    MECANICO ||--o{ ORDEN_TRABAJO : atiende
    ORDEN_TRABAJO ||--o{ REPUESTO_USADO : incluye
    PRODUCTO ||--o{ REPUESTO_USADO : "se instala en"
    REPUESTO_USADO ||--o{ MOVIMIENTO_INVENTARIO : origina
    COMPRA ||--o{ MOVIMIENTO_INVENTARIO : origina
    PRODUCTO ||--o{ MOVIMIENTO_INVENTARIO : registra
    ORDEN_TRABAJO ||--o| FACTURA : "se cobra con"
    PROVEEDOR ||--o{ OFERTA_PROVEEDOR : ofrece
    PRODUCTO ||--o{ OFERTA_PROVEEDOR : "se cotiza en"
    OFERTA_PROVEEDOR ||--o{ COMPRA : "se compra con"

    CLIENTE {
        ObjectId id PK
        string identificacion UK
        string nombre
        string telefono
    }
    VEHICULO {
        ObjectId id PK
        string placa UK
        string marca
        string modelo
        int anio
        ObjectId cliente_id FK
    }
    MECANICO {
        ObjectId id PK
        string nombre
        string especialidad
        bool activo
    }
    ORDEN_TRABAJO {
        ObjectId id PK
        ObjectId vehiculo_id FK
        ObjectId mecanico_id FK
        string descripcion
        string estado "ABIERTA, FINALIZADA o FACTURADA"
        decimal mano_obra
        datetime fecha_ingreso
        datetime fecha_cierre
    }
    REPUESTO_USADO {
        ObjectId id PK
        ObjectId orden_id FK
        ObjectId producto_id FK
        int cantidad
        decimal precio_unitario
        decimal subtotal
        datetime fecha
    }
    PRODUCTO {
        ObjectId id PK
        string codigo UK
        string nombre
        decimal precio_venta
        int stock
        int stock_minimo
    }
    MOVIMIENTO_INVENTARIO {
        ObjectId id PK
        ObjectId producto_id FK
        string tipo "ENTRADA o SALIDA"
        int cantidad
        int stock_resultante
        datetime fecha
        ObjectId repuesto_usado_id FK "nulo si es compra"
        ObjectId compra_id FK "nulo si es uso en OT"
    }
    FACTURA {
        ObjectId id PK
        string numero UK
        ObjectId orden_id FK
        decimal subtotal
        decimal iva
        decimal total
        string estado "PENDIENTE o PAGADA"
        string metodo_pago
    }
    PROVEEDOR {
        ObjectId id PK
        string ruc UK
        string nombre
    }
    OFERTA_PROVEEDOR {
        ObjectId id PK
        ObjectId proveedor_id FK
        ObjectId producto_id FK
        decimal costo_unitario
        int dias_entrega
        int pedido_minimo
    }
    COMPRA {
        ObjectId id PK
        ObjectId oferta_id FK
        int cantidad
        decimal costo_total
        datetime fecha
    }
```

**Reglas y trazabilidad** (`servicios/services.py`, `inventario/services.py`, `facturacion/services.py`):

- Solo una orden **abierta** admite repuestos; la cantidad debe ser mayor que cero y no mayor al stock.
- El descuento de stock es una sola operación condicional (`stock >= cantidad`), así dos órdenes simultáneas no dejan el stock en negativo; si falla, el registro del repuesto se elimina y no queda nada a medias.
- Cada cambio de stock crea un `MovimientoInventario` con la OT o compra que lo originó y el stock resultante.
- Para finalizar una orden debe tener mecánico asignado; solo una orden finalizada se factura, y una sola vez.
- Una compra respeta el pedido mínimo del proveedor.

## 5. Instrucciones de ejecución

Requisitos: Python 3.10 o superior y una base MongoDB. Lo más simple es un clúster gratuito (M0) de [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register), compartido por todo el equipo.

1. **Clonar e instalar**
   ```bash
   git clone https://github.com/porchlat/proyecto-final-erp.git
   cd proyecto-final-erp
   python -m venv .venv
   # Windows: .venv\Scripts\activate    ·    macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Configurar MongoDB.** Copien `.env.example` como `.env` y peguen su cadena de conexión de Atlas en `MONGODB_URI`. En Atlas, en *Network Access*, permitan su IP (o `0.0.0.0/0` durante el proyecto).
3. **Crear las colecciones y cargar los datos de prueba**
   ```bash
   python manage.py migrate
   python manage.py cargar_datos          # usa --reset para empezar de cero
   ```
4. **Levantar el servidor:** `python manage.py runserver` y abrir http://127.0.0.1:8000
5. **Pruebas automáticas:** `python manage.py test`

*Sin conexión a MongoDB (solo para probar rápido):* definan `DB_ENGINE=sqlite` y usen `python manage.py migrate --run-syncdb`. Ese modo **no** cuenta para el criterio de persistencia de la rúbrica.

**Estructura**

```
erp/          configuración (settings, urls)
servicios/    clientes, vehículos, mecánicos, órdenes de trabajo y la transacción TPS (services.py)
inventario/   repuestos, movimientos, proveedores y compras + comando cargar_datos
facturacion/  facturas con IVA y pagos
gerencia/     panel MIS (indicadores.py) y DSS (dss.py)
templates/    pantallas con un menú común
```

## 6. Datos de prueba, caso válido y excepción

`python manage.py cargar_datos` crea 6 repuestos, 3 proveedores con condiciones distintas (barato y lento, caro y rápido, intermedio con pedido mínimo alto), 4 clientes, 6 vehículos, 3 mecánicos y unas 70 órdenes de trabajo de las últimas 4 semanas, la mayoría facturadas. Varios repuestos quedan bajo su stock mínimo para que el MIS y el DSS tengan algo que mostrar.

| Caso | Pasos | Resultado esperado |
| --- | --- | --- |
| **Válido** | *Servicios → Abrir orden de trabajo* (cualquier vehículo y mecánico). En la orden: repuesto `R001 · Aceite de motor`, cantidad 2 → *Agregar*. Luego mano de obra 15 → *Finalizar* → *Generar factura* | Mensaje verde con el stock restante. La orden muestra el repuesto y un movimiento de **salida** de 2 con enlace a la OT; en *Repuestos y stock* el aceite tiene 2 menos. La factura suma $57,00 + $15,00 = $72,00 + IVA $10,80 = **$82,80**. |
| **Excepción** | En una orden abierta, repuesto `R001`, cantidad 999 | Mensaje rojo "Repuesto no agregado. Stock insuficiente de Aceite de motor 10W-30 (galón): hay X y se pidieron 999." No se crea el repuesto ni el movimiento y el stock no cambia. |
| **DSS** | *Apoyo a decisiones*: `R002 · Filtro de aceite`, presupuesto 100, plazo 7 días, 2 semanas, consumo +20 % | Se recomienda **Importadora AutoAndes** (la más barata que cumple). Con consumo +20 % la compra ya no cabe en el presupuesto y la pantalla avisa que la recomendación cambia. Con plazo 3 días gana Repuestos Express. "Generar la compra recomendada" crea una compra y un movimiento de **entrada**. |

Las pruebas automáticas (`servicios/tests.py`) verifican estos mismos casos.

## 7. Registro del equipo

*(Completen las tareas, el aporte y el enlace con su usuario de GitHub.)*

| Integrante | Rol | Tareas asignadas | Aporte realizado | Evidencia |
| --- | --- | --- | --- | --- |
| Diego Terán | | | | [commits](https://github.com/porchlat/proyecto-final-erp/commits?author=USUARIO) |
| Carlos Chalparizan | | | | [commits](https://github.com/porchlat/proyecto-final-erp/commits?author=USUARIO) |
| Dario Franco | | | | [commits](https://github.com/porchlat/proyecto-final-erp/commits?author=USUARIO) |

**Cómo revisamos e integramos el trabajo.** Cada tarea se hizo en una rama propia y se unió a `main` mediante un pull request revisado por otro integrante, después de ejecutar `python manage.py test`. *(Ajusten a lo que realmente hicieron.)*
