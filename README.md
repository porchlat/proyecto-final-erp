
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

### 1.1 Contexto empresarial

AutoCore ERP está orientado a talleres automotrices dedicados al mantenimiento y reparación de vehículos particulares y de flotas. Estos talleres realizan actividades relacionadas con la atención de clientes, reparación de vehículos, gestión de repuestos, compras a proveedores y facturación de servicios.

El sistema busca integrar estas actividades para facilitar el intercambio de información entre las diferentes áreas del taller, evitando la duplicación de registros y mejorando el control de las operaciones.

### 1.2 Módulos del sistema

| Módulo | Área responsable | Funcionalidades |
| --- | --- | --- |
| Gestión de servicios | Recepción y taller | Registro de clientes, vehículos y mecánicos. Creación y finalización de órdenes de trabajo y registro de repuestos utilizados. |
| Inventario y compras | Bodega y compras | Control de repuestos, existencias, stock mínimo, movimientos de inventario y compras a proveedores. |
| Gestión financiera | Caja y finanzas | Generación de facturas con IVA del 15 % y registro de pagos. |
| Reportes gerenciales (MIS) | Gerencia | Consulta de indicadores de facturación e inventario para conocer el estado del negocio. |
| Apoyo a decisiones (DSS) | Gerencia y compras | Comparación de proveedores y recomendación de compras según las necesidades del taller. |

**Funcionalidades pendientes de implementación:** registro y autenticación de usuarios, administración de empleados, roles y permisos de acceso. El alcance definitivo de estas funcionalidades se actualizará conforme avance el desarrollo.

### 1.3 Sistema de procesamiento de transacciones (TPS)

El TPS permite registrar las operaciones diarias del taller y compartir la información generada entre los diferentes módulos del ERP.

Cuando se registra un repuesto utilizado en una orden de trabajo, se realiza el siguiente proceso:

1. Se verifica que la orden de trabajo esté abierta.
2. Se valida que la cantidad solicitada sea mayor que cero y que exista suficiente stock.
3. Se registra el repuesto utilizado y se descuenta automáticamente la cantidad correspondiente del inventario.
4. Se genera un movimiento de inventario de salida asociado al repuesto utilizado en la orden de trabajo.
5. El valor del repuesto se incorpora al subtotal de la orden.
6. Una vez finalizada la reparación, se genera la factura correspondiente, incluyendo los repuestos, la mano de obra y el IVA.

De esta manera, una misma operación genera información que puede ser utilizada por las áreas de servicios, inventario y finanzas.

**Datos compartidos entre módulos:**

- `Producto`: información del repuesto, precio, stock y stock mínimo.
- `OrdenTrabajo`: información de la reparación del vehículo.
- `RepuestoUsado`: cantidad y valor de los repuestos utilizados.
- `MovimientoInventario`: registro de entradas y salidas de repuestos.
- `Factura`: valores correspondientes al servicio realizado.

### 1.4 Sistema de información gerencial (MIS)

El MIS utiliza la información registrada en las operaciones del ERP para generar indicadores que permitan al gerente conocer el estado del taller.

| Indicador | Fórmula | Período | Pregunta de gestión |
| --- | --- | --- | --- |
| Ingresos facturados por semana | Suma del valor total de las facturas de cada semana. | Últimas 4 semanas | ¿La facturación del taller aumenta o disminuye semanalmente? |
| Variación porcentual de facturación | ((Facturación actual - Facturación anterior) / Facturación anterior) × 100 | Comparación semanal | ¿En qué porcentaje ha cambiado la facturación? |
| Porcentaje de repuestos bajo stock mínimo | (Cantidad de repuestos bajo stock mínimo / Total de repuestos) × 100 | Al momento de la consulta | ¿Existe riesgo de detener reparaciones por falta de repuestos? |

Estos indicadores permiten identificar cambios en la facturación y posibles problemas de disponibilidad de repuestos sin necesidad de revisar individualmente cada transacción.

### 1.5 Sistema de apoyo a decisiones (DSS)

El DSS tiene como objetivo apoyar al gerente o al encargado de compras en la selección de proveedores para reabastecer los repuestos del taller.

**Pregunta de decisión:** ¿A qué proveedor conviene comprar para reabastecer un determinado repuesto?

Para generar una recomendación, el sistema considera los siguientes elementos:

| Elemento | Descripción |
| --- | --- |
| Alternativas | Ofertas disponibles de los diferentes proveedores. |
| Datos del ERP | Consumo de repuestos durante las últimas cuatro semanas, stock actual y stock mínimo. |
| Condiciones del proveedor | Costo unitario, tiempo de entrega y cantidad mínima de compra. |
| Restricciones | Presupuesto disponible y plazo máximo de entrega. |
| Variable de análisis | Variación porcentual del consumo de repuestos. |

**Cálculo del consumo semanal:**

Consumo semanal = Unidades utilizadas durante las últimas 4 semanas / 4

**Cálculo de la cantidad necesaria:**

Cantidad necesaria = Consumo estimado durante las semanas a cubrir (redondeado hacia arriba) + Stock mínimo - Stock actual.

Si el resultado es negativo, la cantidad necesaria será cero. Cuando se requiera una compra, se deberá respetar la cantidad mínima establecida por cada proveedor.

**Regla de decisión:**

El sistema selecciona al proveedor con el menor costo total entre aquellos que cumplen las restricciones de presupuesto y plazo de entrega. Si dos proveedores presentan el mismo costo, se recomienda aquel que tenga el menor tiempo de entrega.

Además, el DSS permite comparar un escenario base con otro en el que se modifica el consumo de repuestos (por defecto, un incremento del 20 %), para determinar si este cambio afecta la recomendación de compra.

Si existe una alternativa válida y se requieren repuestos, el usuario puede generar la compra recomendada, actualizando el inventario y registrando el movimiento de entrada correspondiente.

---

## 2. Análisis del sistema de información

### 2.1 Identificación del problema

En un taller automotriz, las áreas de recepción, mecánica, bodega y caja pueden trabajar con registros separados, lo que dificulta el intercambio de información y el seguimiento de las operaciones.

Entre los principales problemas identificados se encuentran:

- Dificultad para conocer el estado de las reparaciones de cada vehículo.
- Diferencias entre las existencias registradas y el inventario físico de repuestos.
- Falta de actualización del inventario al utilizar repuestos en una reparación.
- Errores en la facturación al calcular manualmente los costos de los repuestos y la mano de obra.
- Dificultad para obtener información que permita tomar decisiones sobre las compras y el funcionamiento del taller.

AutoCore ERP propone solucionar estos problemas mediante la integración de las diferentes áreas en un mismo sistema de información.

### 2.2 Actores y necesidades de información

Cada actor que interviene en las actividades del taller necesita información diferente para realizar sus funciones.

| Actor | Información para operar | Información para supervisar o decidir |
| --- | --- | --- |
| Cliente | Información de su vehículo y del servicio solicitado. | Estado de la reparación y valor del servicio. |
| Recepcionista | Datos de clientes, vehículos y órdenes de trabajo. | Órdenes abiertas y órdenes finalizadas pendientes de facturar. |
| Mecánico | Orden de trabajo, reparación solicitada y disponibilidad de repuestos. | Estado de las reparaciones a su cargo. |
| Bodeguero | Existencias, entradas, salidas y compras de repuestos. | Productos que se encuentran bajo el stock mínimo. |
| Cajero | Detalle de repuestos utilizados, mano de obra y valores de las facturas. | Facturas pendientes de pago. |
| Gerente | Información general de las operaciones del taller. | Facturación semanal, disponibilidad de repuestos y comparación de proveedores. |

Los actores representan a las personas que intervienen en los procesos del taller. La asignación de cuentas individuales y permisos de acceso se encuentra pendiente de definición e implementación.

### 2.3 Integración del sistema ERP

AutoCore ERP se considera un sistema de planificación de recursos empresariales porque integra las áreas de servicios, inventario, compras y gestión financiera mediante una base de datos compartida.

Cuando se registra un repuesto utilizado en una orden de trabajo, esta información permite actualizar el inventario, calcular el costo de la reparación y generar la factura correspondiente, sin necesidad de registrar los mismos datos varias veces.

A partir de estas operaciones, el sistema también genera información gerencial y permite analizar diferentes alternativas de compra.

| Tipo de sistema | Aplicación en AutoCore ERP |
| --- | --- |
| TPS | Registra las operaciones diarias, como órdenes de trabajo, movimientos de inventario, compras, facturas y pagos. |
| MIS | Genera indicadores a partir de las transacciones registradas para facilitar el seguimiento del taller. |
| DSS | Analiza alternativas de compra y recomienda proveedores según las restricciones establecidas. |

### 2.4 Recorrido de la información entre sistemas

Para comprender cómo se relacionan los diferentes sistemas de información, se considera una orden de trabajo de un vehículo Toyota Hilux en la que se utilizan dos galones de aceite de motor.

**TPS — Procesamiento de la transacción**

El mecánico registra los dos galones de aceite utilizados en la orden de trabajo. El inventario disminuye de 16 a 14 unidades y se genera un movimiento de salida asociado a la orden.

Una vez finalizada la reparación, se genera la factura con los siguientes valores:

| Concepto | Valor |
| --- | ---: |
| Repuestos utilizados | $57,00 |
| Mano de obra | $15,00 |
| Subtotal | $72,00 |
| IVA (15 %) | $10,80 |
| Total de la factura | $82,80 |

**MIS — Información gerencial**

El valor de $82,80 se incorpora al indicador de facturación semanal. Además, como el aceite queda con 14 unidades y su stock mínimo es de 20, se incluye dentro del indicador de repuestos bajo stock mínimo.

**DSS — Apoyo a la toma de decisiones**

Los dos galones utilizados forman parte del consumo registrado durante las últimas cuatro semanas. Esta información permite recalcular la cantidad necesaria de repuestos y evaluar las ofertas de los proveedores según el presupuesto y el plazo de entrega.

De esta manera, una operación realizada en el taller genera información útil tanto para las actividades diarias como para la supervisión y la toma de decisiones.

### 2.5 Resultados esperados del sistema

La integración de los módulos permite obtener los siguientes resultados:

- Actualización automática del inventario al registrar un repuesto utilizado.
- Registro de movimientos de inventario relacionados con las órdenes de trabajo y las compras.
- Generación de facturas utilizando la información registrada en las órdenes.
- Actualización de los indicadores gerenciales a partir de las transacciones.
- Apoyo en la selección de proveedores para el reabastecimiento de repuestos.

Estos resultados deberán verificarse mediante las pruebas funcionales del ERP.

### 2.6 Medición del impacto en la empresa

Para evaluar el impacto de AutoCore ERP en el funcionamiento del taller, se propone comparar los resultados antes y después de su implementación.

| Aspecto evaluado | Forma de medición | Mejora esperada |
| --- | --- | --- |
| Control de inventario | Comparar las existencias registradas en el sistema con el conteo físico de los repuestos. | Disminuir las diferencias de inventario. |
| Tiempo de facturación | Medir el tiempo transcurrido desde la finalización de una reparación hasta la generación de su factura. | Reducir el tiempo necesario para facturar. |

Estas mediciones permitirán determinar si la implementación del ERP mejora el control de la información y la eficiencia de las operaciones del taller.

---

## 3. Modelo BPMN

### 3.1 Descripción del proceso

El modelo BPMN 2.0 representa el proceso de reparación y facturación de un vehículo, desde la solicitud del servicio por parte del cliente hasta la entrega del vehículo.

El diagrama permite identificar las actividades de cada área del taller, las decisiones que se toman durante el proceso y la intervención de AutoCore ERP en la gestión de la información.

### 3.2 Diagrama del proceso

<p align="center">
  <img src="docs/proceso_reparacion.png" alt="Modelo BPMN de AutoCore ERP" width="100%">
</p>

**Archivo editable:** [Abrir modelo en formato draw.io](docs/proceso_reparacion.drawio).

### 3.3 Participantes y responsabilidades

El diagrama está dividido en dos participantes principales: el cliente y el taller automotriz. Dentro del taller se establecen cinco carriles que representan las áreas responsables de las actividades.

| Participante o carril | Responsabilidad |
| --- | --- |
| Cliente | Solicitar el servicio, recibir la factura, realizar el pago y recibir el vehículo. |
| Recepción | Registrar o identificar al cliente y su vehículo, abrir la orden de trabajo y asignar un mecánico. |
| Mecánico | Diagnosticar el vehículo, registrar los repuestos utilizados, realizar la reparación y finalizar la orden. |
| Sistema ERP | Validar los registros, actualizar el inventario, calcular los costos, generar la factura y registrar el pago. |
| Bodega / Compras | Evaluar proveedores mediante el DSS y gestionar el reabastecimiento de repuestos. |
| Caja | Solicitar la factura, recibir el pago y entregar el vehículo. |

### 3.4 Decisiones del proceso

Durante el proceso se utilizan compuertas exclusivas para determinar el flujo que debe seguirse según las condiciones de cada operación.

| Decisión | Finalidad |
| --- | --- |
| ¿Requiere repuestos? | Determinar si la reparación necesita utilizar repuestos del inventario. |
| ¿Registro válido? | Verificar que la orden esté abierta y que la cantidad ingresada sea válida. |
| ¿Stock suficiente? | Comprobar la disponibilidad del repuesto antes de registrar su salida. |
| ¿Algún repuesto usado está bajo el mínimo? | Identificar la necesidad de realizar un reabastecimiento preventivo. |
| ¿Alternativa válida? | Determinar si existe un proveedor que cumpla las restricciones establecidas en el DSS. |

### 3.5 Rutas de excepción

El modelo contempla diferentes situaciones que pueden impedir la continuación normal del proceso:

- **Registro inválido:** el ERP rechaza la operación y permite corregir la información ingresada.
- **Stock insuficiente:** el sistema informa la falta de existencias sin modificar el inventario. Bodega evalúa las alternativas de compra mediante el DSS.
- **Alternativa de compra disponible:** se gestiona la compra, se registra la entrada de los repuestos y se vuelve a intentar su registro en la orden.
- **Sin alternativa de compra:** la orden queda pendiente de reabastecimiento hasta que se disponga de los repuestos necesarios.

### 3.6 Actividades paralelas

El modelo utiliza una compuerta paralela para representar dos actividades que pueden desarrollarse de manera independiente:

- Continuar con la reparación, registrar la mano de obra y finalizar la orden de trabajo.
- Revisar los niveles de inventario y evaluar la necesidad de reabastecer los repuestos utilizados.

De esta manera, el reabastecimiento preventivo no impide que una reparación con los repuestos necesarios pueda finalizarse y facturarse.

### 3.7 Integración con AutoCore ERP

El modelo BPMN permite visualizar la relación entre las áreas de servicios, inventario, compras y facturación.

Las transacciones registradas durante el proceso generan información que posteriormente es utilizada por el MIS para calcular los indicadores gerenciales y por el DSS para evaluar alternativas de compra.

Las actividades físicas, como la reparación, la recepción de mercadería y la entrega del vehículo, son realizadas por el personal del taller. El ERP se encarga del registro, procesamiento e integración de la información relacionada con estas actividades.

---

## 4. Modelo de datos

### 4.1 Descripción del modelo

AutoCore ERP utiliza MongoDB como base de datos principal para almacenar la información generada por las diferentes áreas del taller automotriz.

El modelo de datos está compuesto por 11 entidades que representan los clientes, vehículos, órdenes de trabajo, repuestos, movimientos de inventario, proveedores, compras y facturas.

Cada documento utiliza un identificador único de tipo `ObjectId`. Las relaciones entre entidades permiten compartir información entre los módulos sin necesidad de duplicar registros.

### 4.2 Entidades del sistema

| Entidad | Módulo | Descripción |
| --- | --- | --- |
| Cliente | Servicios | Almacena los datos de los clientes del taller. |
| Vehiculo | Servicios | Registra los vehículos asociados a cada cliente. |
| Mecanico | Servicios | Almacena la información de los mecánicos y sus especialidades. |
| OrdenTrabajo | Servicios | Registra las reparaciones solicitadas y su estado. |
| RepuestoUsado | Servicios | Registra los repuestos utilizados en cada orden de trabajo. |
| Producto | Inventario | Almacena los repuestos, precios y cantidades disponibles. |
| MovimientoInventario | Inventario | Registra las entradas y salidas de repuestos. |
| Proveedor | Compras | Almacena la información de los proveedores. |
| OfertaProveedor | Compras | Registra los precios y condiciones de compra de cada proveedor. |
| Compra | Compras | Almacena las compras de repuestos recibidas por el taller. |
| Factura | Finanzas | Registra los valores de facturación y la información del pago. |

### 4.3 Diagrama entidad-relación

El siguiente diagrama representa las entidades, sus atributos y las relaciones existentes en los modelos de Django.

```mermaid
erDiagram
    CLIENTE ||--o{ VEHICULO : posee
    VEHICULO ||--o{ ORDEN_TRABAJO : ingresa
    MECANICO |o--o{ ORDEN_TRABAJO : atiende
    ORDEN_TRABAJO ||--o{ REPUESTO_USADO : incluye
    PRODUCTO ||--o{ REPUESTO_USADO : corresponde
    REPUESTO_USADO |o--o{ MOVIMIENTO_INVENTARIO : origina
    COMPRA |o--o{ MOVIMIENTO_INVENTARIO : origina
    PRODUCTO ||--o{ MOVIMIENTO_INVENTARIO : registra
    ORDEN_TRABAJO ||--o| FACTURA : genera
    PROVEEDOR ||--o{ OFERTA_PROVEEDOR : ofrece
    PRODUCTO ||--o{ OFERTA_PROVEEDOR : cotiza
    OFERTA_PROVEEDOR ||--o{ COMPRA : permite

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
        ObjectId mecanico_id FK "Opcional"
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
        ObjectId repuesto_usado_id FK "Opcional"
        ObjectId compra_id FK "Opcional"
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

    FACTURA {
        ObjectId id PK
        string numero UK
        ObjectId orden_id FK,UK
        datetime fecha
        decimal repuestos
        decimal mano_obra
        decimal subtotal
        decimal iva
        decimal total
        string estado "PENDIENTE o PAGADA"
        string metodo_pago
        datetime fecha_pago
    }
```

**Identificadores utilizados:**

- `PK`: identificador principal de cada entidad.
- `FK`: referencia hacia otra entidad.
- `UK`: atributo cuyo valor debe ser único.

### 4.4 Relaciones entre entidades

| Entidades relacionadas | Cardinalidad | Descripción |
| --- | --- | --- |
| Cliente - Vehiculo | 1:N | Un cliente puede tener varios vehículos. |
| Vehiculo - OrdenTrabajo | 1:N | Un vehículo puede tener varias órdenes de trabajo. |
| Mecanico - OrdenTrabajo | 1:N | Un mecánico puede atender varias órdenes. Una orden puede crearse sin mecánico asignado. |
| OrdenTrabajo - RepuestoUsado | 1:N | Una orden puede incluir varios repuestos o no requerir ninguno. |
| Producto - RepuestoUsado | 1:N | Un producto puede utilizarse en diferentes reparaciones. |
| RepuestoUsado - MovimientoInventario | 1:N | Permite identificar los movimientos originados por el uso de repuestos. |
| Compra - MovimientoInventario | 1:N | Permite identificar los movimientos originados por una compra. |
| Producto - MovimientoInventario | 1:N | Un producto puede tener varios movimientos de entrada y salida. |
| OrdenTrabajo - Factura | 1:1 | Una orden puede generar como máximo una factura. |
| Proveedor - OfertaProveedor | 1:N | Un proveedor puede registrar varias ofertas. |
| Producto - OfertaProveedor | 1:N | Un producto puede tener diferentes ofertas de proveedores. |
| OfertaProveedor - Compra | 1:N | Una oferta puede utilizarse en varias compras. |

Las referencias a `RepuestoUsado` y `Compra` dentro de `MovimientoInventario` son opcionales, debido a que el origen del movimiento depende del tipo de operación realizada.

### 4.5 Reglas de negocio e integridad de los datos

Para mantener la coherencia de la información entre los módulos se establecen las siguientes reglas:

- La identificación del cliente, placa del vehículo, código del producto, RUC del proveedor y número de factura deben ser únicos.
- Solo las órdenes de trabajo abiertas permiten registrar repuestos utilizados.
- La cantidad de repuestos utilizados debe ser mayor que cero.
- La cantidad solicitada no puede superar el stock disponible.
- El descuento de stock se realiza mediante una actualización condicional para evitar existencias negativas.
- Si la operación de descuento falla, el sistema intenta eliminar el registro del repuesto utilizado.
- Para finalizar una orden de trabajo debe existir un mecánico asignado.
- El valor de la mano de obra no puede ser negativo.
- Solo las órdenes finalizadas pueden generar una factura.
- Una orden de trabajo no puede tener más de una factura.
- Las compras deben respetar la cantidad mínima establecida por el proveedor.
- El registro de pagos debe utilizar un método de pago válido y evitar pagos duplicados.

### 4.6 Trazabilidad e integración de la información

El modelo de datos permite relacionar las operaciones realizadas en los diferentes módulos del ERP.

Cuando se utiliza un repuesto en una reparación, el registro de `RepuestoUsado` relaciona el producto con la orden de trabajo. A partir de esta operación se genera un `MovimientoInventario` de salida y se actualiza la cantidad disponible.

Los valores de los repuestos utilizados y la mano de obra permiten calcular la factura correspondiente a la orden de trabajo.

Por otra parte, las compras realizadas a los proveedores generan movimientos de entrada que incrementan las existencias del inventario.

La información almacenada también es utilizada por los sistemas MIS y DSS para generar indicadores gerenciales y evaluar alternativas de reabastecimiento.

### 4.7 Implementación del modelo

Los modelos de datos se encuentran definidos en los siguientes archivos:

| Archivo | Entidades implementadas |
| --- | --- |
| [servicios/models.py](servicios/models.py) | Cliente, Vehiculo, Mecanico, OrdenTrabajo y RepuestoUsado. |
| [inventario/models.py](inventario/models.py) | Producto, Proveedor, OfertaProveedor, Compra y MovimientoInventario. |
| [facturacion/models.py](facturacion/models.py) | Factura. |

Las reglas relacionadas con las operaciones del negocio se encuentran en los archivos `services.py` de los módulos correspondientes.

El modelo de datos se actualizará conforme se incorporen las funcionalidades de registro de usuarios, autenticación y permisos de acceso.

---

## 5. Instrucciones de ejecución

### 5.1 Requisitos previos

Para instalar y ejecutar AutoCore ERP se necesitan las siguientes herramientas:

| Herramienta | Finalidad |
| --- | --- |
| Python 3.10 o superior | Ejecutar el sistema. |
| pip | Instalar las dependencias del proyecto. |
| Git | Descargar y actualizar el repositorio. |
| MongoDB Atlas | Almacenar la información del ERP. |
| Visual Studio Code | Editar el código y ejecutar el proyecto. |
| Navegador web | Acceder a la interfaz del sistema. |

Visual Studio Code es el editor utilizado durante el desarrollo, aunque no es obligatorio para ejecutar el sistema.

### 5.2 Descargar el proyecto

Abrir una terminal y ejecutar:

```bash
git clone https://github.com/porchlat/proyecto-final-erp.git
cd proyecto-final-erp
```

Debido a que el repositorio es privado, es necesario contar con permisos de acceso y autenticar la cuenta de GitHub.

Para abrir el proyecto en Visual Studio Code:

```bash
code .
```

### 5.3 Crear el entorno virtual

El entorno virtual permite instalar las dependencias del ERP de manera independiente, evitando conflictos con otros proyectos de Python.

```bash
python -m venv .venv
```

Activar el entorno según el sistema operativo y la terminal utilizada.

**Windows (CMD):**

```cmd
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS y Linux:**

```bash
source .venv/bin/activate
```

Si PowerShell bloquea la ejecución de scripts, se puede utilizar CMD como alternativa.

### 5.4 Instalación de dependencias

Con el entorno virtual activado, ejecutar:

```bash
python -m pip install -r requirements.txt
```

Las principales dependencias utilizadas por el proyecto son:

| Dependencia | Finalidad |
| --- | --- |
| Django | Desarrollo y funcionamiento de la aplicación web. |
| Django MongoDB Backend | Integración de Django con MongoDB. |
| PyMongo | Comunicación con la base de datos MongoDB. |
| Python-dotenv | Lectura de las variables de entorno. |

Para verificar la configuración del proyecto:

```bash
python manage.py check
```

### 5.5 Configuración de MongoDB

MongoDB es la base de datos principal de AutoCore ERP.

Para establecer la conexión:

1. Crear o disponer de un clúster en MongoDB Atlas.
2. Configurar un usuario con los permisos necesarios sobre la base de datos.
3. Autorizar la dirección IP del equipo desde Network Access.
4. Crear una copia del archivo `.env.example` con el nombre `.env`.
5. Configurar la cadena de conexión en la variable `MONGODB_URI`.
6. Configurar el nombre de la base de datos mediante `MONGODB_DB`, si corresponde.

El archivo `.env` contiene información de configuración y credenciales que no deben compartirse públicamente ni subirse al repositorio.

Una vez configurada la conexión, ejecutar:

```bash
python manage.py migrate
```

### 5.6 Ejecución local mediante SQLite

El proyecto también permite utilizar SQLite como alternativa para realizar pruebas locales sin necesidad de establecer una conexión con MongoDB.

**Windows (CMD):**

```cmd
set DB_ENGINE=sqlite
python manage.py migrate --run-syncdb
```

**Windows (PowerShell):**

```powershell
$env:DB_ENGINE="sqlite"
python manage.py migrate --run-syncdb
```

**macOS y Linux:**

```bash
export DB_ENGINE=sqlite
python manage.py migrate --run-syncdb
```

Esta configuración permite realizar pruebas de manera independiente, sin modificar la información almacenada en MongoDB.

SQLite se utiliza únicamente como alternativa de desarrollo y pruebas. MongoDB continúa siendo la base de datos principal del proyecto y la utilizada para cumplir el requisito de persistencia.

### 5.7 Carga de datos de prueba

Para generar los registros de ejemplo del sistema:

```bash
python manage.py cargar_datos
```

Este comando permite cargar clientes, vehículos, mecánicos, repuestos, proveedores, órdenes de trabajo y otros registros necesarios para demostrar el funcionamiento de los módulos.

También existe la opción:

```bash
python manage.py cargar_datos --reset
```

Esta opción debe utilizarse únicamente cuando se desea reiniciar los datos de prueba y se ha comprobado que no se eliminará información necesaria para otros integrantes del equipo.

### 5.8 Ejecución del sistema

Para iniciar el servidor de desarrollo:

```bash
python manage.py runserver
```

Una vez iniciado, acceder desde el navegador a:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

Para detener el servidor, utilizar `Ctrl + C` en la terminal.

### 5.9 Pruebas automáticas

El proyecto incluye pruebas automáticas para verificar las principales reglas de negocio y la integración entre los módulos.

Para ejecutarlas:

```bash
python manage.py test
```

### 5.10 Estructura del proyecto

```text
proyecto-final-erp/
├── docs/
├── erp/
├── servicios/
├── inventario/
├── facturacion/
├── gerencia/
├── templates/
├── static/
├── .env.example
├── .gitignore
├── iniciar.bat
├── manage.py
├── requirements.txt
└── README.md
```

| Directorio o archivo | Descripción |
| --- | --- |
| docs/ | Diagramas y recursos gráficos del proyecto. |
| erp/ | Configuración general del sistema y rutas principales. |
| servicios/ | Clientes, vehículos, mecánicos y órdenes de trabajo. |
| inventario/ | Repuestos, proveedores, compras y movimientos de inventario. |
| facturacion/ | Generación de facturas y registro de pagos. |
| gerencia/ | Indicadores MIS y sistema de apoyo a decisiones DSS. |
| templates/ | Plantillas HTML de la interfaz del sistema. |
| static/ | Recursos estáticos y estilos de la aplicación. |
| .env.example | Ejemplo de configuración de las variables de entorno. |
| .gitignore | Archivos y directorios excluidos del control de versiones. |
| iniciar.bat | Archivo de inicio para Windows. |
| manage.py | Administración y ejecución del proyecto Django. |
| requirements.txt | Dependencias necesarias para ejecutar el sistema. |
| README.md | Documentación general del proyecto. |

### 5.11 Actualización del repositorio

Para obtener los cambios realizados por los demás integrantes del equipo, desde la carpeta del proyecto se puede ejecutar:

```bash
git pull
```

Antes de actualizar el repositorio, se recomienda comprobar si existen modificaciones locales pendientes mediante:

```bash
git status
```

De esta manera, los integrantes pueden mantener sus copias locales actualizadas durante el desarrollo del ERP.

---

## 6. Datos de prueba, caso válido y excepción

### 6.1 Datos de prueba

Para facilitar la demostración del funcionamiento de AutoCore ERP, el sistema dispone de un conjunto de registros de ejemplo que pueden cargarse mediante el siguiente comando:

```bash
python manage.py cargar_datos
```

Los datos generados incluyen:

| Registro | Cantidad |
| --- | ---: |
| Repuestos | 6 |
| Proveedores | 3 |
| Clientes | 4 |
| Vehículos | 6 |
| Mecánicos | 3 |
| Órdenes de trabajo | Aproximadamente 70 |

Las órdenes de trabajo corresponden a las últimas cuatro semanas y la mayoría se encuentran facturadas. Además, algunos repuestos presentan existencias inferiores a su stock mínimo, lo que permite demostrar el funcionamiento del MIS y DSS.

### 6.2 Caso válido: reparación y facturación

**Objetivo:** comprobar la integración entre los módulos de servicios, inventario y facturación.

**Procedimiento:**

1. Abrir una nueva orden de trabajo.
2. Seleccionar un vehículo y asignar un mecánico.
3. Agregar el repuesto `R001 - Aceite de motor`.
4. Ingresar una cantidad de 2 unidades.
5. Verificar la actualización del inventario y el movimiento de salida.
6. Registrar un valor de $15,00 por mano de obra.
7. Finalizar la orden de trabajo.
8. Generar la factura correspondiente.

**Resultado esperado:**

El sistema registra los repuestos utilizados, descuenta dos unidades del inventario y genera un movimiento de salida asociado a la orden de trabajo.

La factura debe presentar los siguientes valores:

| Concepto | Valor |
| --- | ---: |
| Repuestos utilizados | $57,00 |
| Mano de obra | $15,00 |
| Subtotal | $72,00 |
| IVA (15 %) | $10,80 |
| Total | **$82,80** |

La información generada también debe reflejarse en los indicadores gerenciales.

### 6.3 Caso de excepción: stock insuficiente

**Objetivo:** comprobar que el sistema impida registrar una cantidad de repuestos superior a las existencias disponibles.

**Procedimiento:**

1. Seleccionar una orden de trabajo abierta.
2. Seleccionar el repuesto `R001 - Aceite de motor`.
3. Ingresar una cantidad de 999 unidades.
4. Intentar agregar el repuesto a la orden.

**Resultado esperado:**

El sistema muestra un mensaje indicando que no existe suficiente stock para realizar la operación.

- No se registra el repuesto en la orden.
- No se genera un movimiento de salida.
- Las existencias del inventario permanecen sin cambios.
- El valor de la orden de trabajo no se modifica.

### 6.4 Caso de prueba del DSS

**Objetivo:** comprobar que el sistema permita comparar proveedores y generar recomendaciones de compra según diferentes condiciones.

Para realizar la prueba se utilizan los siguientes parámetros:

| Parámetro | Valor |
| --- | --- |
| Repuesto | R002 - Filtro de aceite |
| Presupuesto disponible | $100,00 |
| Plazo máximo de entrega | 7 días |
| Cobertura de consumo | 2 semanas |
| Variación del consumo | +20 % |

**Resultados esperados con los datos de prueba originales:**

- En el escenario base se recomienda Importadora AutoAndes por presentar el menor costo entre las alternativas válidas.
- Al incrementar el consumo en un 20 %, la compra recomendada supera el presupuesto disponible y el sistema informa el cambio en la recomendación.
- Al reducir el plazo máximo de entrega a 3 días, se recomienda Repuestos Express.
- Al generar una compra válida, se actualiza el inventario y se registra el movimiento de entrada correspondiente.

Los resultados pueden variar si se modifican las existencias, el consumo histórico o las condiciones de los proveedores.

### 6.5 Pruebas automáticas

El proyecto incluye pruebas automáticas en el archivo [servicios/tests.py](servicios/tests.py), orientadas a comprobar las principales reglas de negocio.

| Prueba | Validación |
| --- | --- |
| Registro válido de repuestos | Descuento de inventario y actualización del costo de la orden. |
| Stock insuficiente | Rechazo de la operación sin modificar las existencias. |
| Mensajes de error | Visualización del mensaje correspondiente ante una operación inválida. |
| Orden finalizada | Impedir el registro de nuevos repuestos. |
| Facturación | Cálculo del IVA y prevención de facturas duplicadas. |
| Indicadores MIS | Actualización de los indicadores mediante las transacciones registradas. |
| Recomendaciones DSS | Selección de proveedores y comparación de escenarios. |

Para ejecutar las pruebas:

```bash
python manage.py test
```

Los resultados definitivos de las pruebas se verificarán antes de la entrega del proyecto.

---

## 7. Registro del equipo

### 7.1 Distribución de responsabilidades y aportes

| Integrante | Rol | Tareas asignadas | Aporte realizado | Evidencia |
| --- | --- | --- | --- | --- |
| Diego Terán | | | | |
| Carlos Chalparizan | | | | |
| Dario Franco | | | | |

### 7.2 Seguimiento del desarrollo

El equipo utiliza GitHub como herramienta de control de versiones para mantener un registro de las modificaciones realizadas durante el desarrollo de AutoCore ERP.

El historial del repositorio permite consultar los cambios realizados, sus fechas y los integrantes responsables de cada modificación.

- [Repositorio del proyecto](https://github.com/porchlat/proyecto-final-erp)
- [Historial de commits](https://github.com/porchlat/proyecto-final-erp/commits/main/)

La distribución definitiva de responsabilidades, los aportes individuales y sus respectivas evidencias se completarán al finalizar el desarrollo del proyecto.
