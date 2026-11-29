# FitJourney Statistics — Especificación funcional

| Campo | Valor |
|---|---|
| Módulo técnico | `fitjourney_statistics` |
| Nombre del panel | Mi progreso |
| Versión objetivo | Odoo 19 Community |
| Versión de la especificación | 0.1.4 |
| Estado funcional | Aprobado |

## 1. Propósito y alcance

Mi progreso será la primera pantalla al abrir FitJourney. Reunirá la
evolución corporal y la progresión de carga por ejercicio en un panel de
consulta personal.

El panel tendrá un menú propio bajo el menú raíz de FitJourney. El inicio de
sesión general de Odoo conservará su comportamiento habitual.
[Selección de la acción inicial de una aplicación](https://github.com/odoo/odoo/blob/19.0/addons/web/models/ir_ui_menu.py#L39-L51)

## 2. Requisitos funcionales

### STAT-RF-001 — Entrada principal

Los usuarios del grupo FitJourney User podrán abrir Mi progreso. El menú
ocupará la primera posición dentro de FitJourney y seguirá disponible para
volver al panel desde las demás secciones de la aplicación.
El módulo agregador `fitjourney` incluirá el panel en la instalación estándar.

### STAT-RF-002 — Periodo de consulta

Un filtro común acotará todas las gráficas a los últimos 30 días, 90 días o
12 meses. El periodo predeterminado será de 30 días. Los puntos se mostrarán
en orden cronológico, con su fecha y su unidad. Cada gráfica sin registros en
el periodo mostrará «Sin datos para este periodo».

El panel indicará cuándo está cargando el historial y permitirá volver a
intentar la consulta si falla. Cuando el usuario cambie varios filtros antes
de recibir respuesta, el panel mostrará el resultado de la consulta más reciente.

### STAT-RF-003 a STAT-RF-007 — Series de progreso

| Requisito | Gráfica | Significado de cada punto |
|---|---|---|
| STAT-RF-003 | Carga por ejercicio (kg) | Mayor carga registrada para el ejercicio seleccionado en una sesión. |
| STAT-RF-004 | Peso corporal (kg) | Un punto por pesaje registrado en el perfil. |
| STAT-RF-006 | Grasa corporal (%) | Un punto por medición del porcentaje de grasa. |
| STAT-RF-007 | Frecuencia cardiaca en reposo (ppm) | Un punto por medición en reposo registrada en el perfil. |

Las cuatro gráficas de Mi progreso se mostrarán en tarjetas compactas, en
dos columnas cuando haya espacio y en una columna en pantallas estrechas.
Los acentos se toman del logotipo de FitJourney.

El selector de carga mostrará los ejercicios registrados en las actividades
del usuario, incluidos los archivados con historial. El primer ejercicio
por nombre será la selección predeterminada. Si un ejercicio aparece en
varios bloques de una sesión, se representará el mayor `weight_kg` positivo
de esos bloques. El cero se omite porque también es el valor de una carga
sin informar. Dos sesiones del mismo día conservarán sus puntos independientes.

STAT-RF-005 conserva el IMC histórico como dato de la consulta.
El cálculo es `peso_kg / (altura_cm / 100)²`. Para cada
pesaje se usará la última altura positiva del perfil registrada en ese
momento o antes, aunque la altura quede fuera del periodo seleccionado.
Si falta esa altura, se omitirá el punto de IMC y se conservará el pesaje
en la gráfica de peso.

La frecuencia media durante una actividad podrá incorporarse como gráfica
independiente.

### STAT-RF-008 — Privacidad

El servidor determinará el perfil a partir del usuario autenticado y
aplicará los permisos y las reglas de registro existentes del ORM.
El panel será personal para User, Manager y Data Administrator.
Las consultas y el selector de ejercicios quedarán limitados a las
actividades y mediciones de ese perfil.

## 3. Arquitectura y modelos reutilizados

El addon dependerá de `fitjourney_core`, `fitjourney_activity` y `web`.
El panel se implementará como una acción cliente Owl y reutilizará la
librería gráfica incluida en Odoo 19 Community.
[Acciones cliente de Odoo 19](https://www.odoo.com/documentation/19.0/developer/reference/frontend/javascript_reference.html#client-actions) ·
[Librería gráfica en Odoo 19](https://github.com/odoo/odoo/blob/19.0/addons/web/static/src/views/graph/graph_renderer.js#L119-L125)

| Modelo existente | Responsabilidad en el panel |
|---|---|
| `fitjourney.profile` | Identificar el perfil del usuario autenticado. |
| `fitjourney.metric` | Proporcionar mediciones fechadas y los valores de peso y altura para el IMC histórico. |
| `fitjourney.metric.type` | Identificar cada magnitud por código técnico. |
| `fitjourney.activity` | Proporcionar la fecha y el perfil propietario de cada sesión. |
| `fitjourney.activity.line` | Proporcionar la carga registrada en cada bloque del ejercicio. |
| `fitjourney.exercise` | Identificar los ejercicios disponibles en el selector. |

Las series del panel se calcularán a partir del historial existente.
El diseño inicial reutiliza los modelos anteriores y prescinde de tablas
adicionales de estadísticas.

La extensión de `fitjourney.profile` expone `get_progress_data` para
consultar el periodo y, opcionalmente, un ejercicio. Devuelve el selector
personal, el ejercicio seleccionado, las cuatro series visibles y el IMC
histórico. Los puntos contienen marcas temporales UTC en milisegundos y
valores numéricos.

## 4. Criterios de aceptación y trazabilidad

| Escenario | Resultado esperado | Requisitos |
|---|---|---|
| Entrada a FitJourney | Un usuario de FitJourney abre la aplicación y llega a Mi progreso. | STAT-RF-001 |
| Cambio de periodo | Al cambiar de 30 a 90 días, todas las gráficas usan el nuevo periodo. Las gráficas vacías muestran el mensaje previsto. | STAT-RF-002 |
| Consulta interrumpida | Si falla la consulta, el usuario puede reintentar con los filtros seleccionados. Una respuesta anterior no reemplaza los datos de una consulta posterior. | STAT-RF-002 |
| Sesión con varias cargas | Un ejercicio con bloques de 60 kg y 70 kg en una sesión produce un punto de 70 kg. Una segunda sesión del mismo día conserva su propio punto. | STAT-RF-003 |
| Historial corporal | Peso, grasa y frecuencia en reposo reflejan las mediciones registradas en el periodo, con su fecha y unidad. | STAT-RF-004, STAT-RF-006, STAT-RF-007 |
| Presentación compacta | Mi progreso muestra cuatro gráficas con los acentos del logotipo y una distribución adaptada al ancho de pantalla. | STAT-RF-003, STAT-RF-004, STAT-RF-006, STAT-RF-007 |
| Consulta de IMC con alturas en fechas distintas | Un pesaje utiliza la altura anterior más reciente aunque esté fuera del periodo. Una altura posterior queda excluida. Un pesaje sin altura previa sigue visible en Peso corporal. | STAT-RF-005 |
| Aislamiento del panel | Dos usuarios con historiales distintos ven solo sus propios datos. Manager y Data Administrator también abren su panel personal. | STAT-RF-008 |

| Requisitos | Estado funcional | Implementación | Verificación en Odoo |
|---|---|---|---|
| STAT-RF-001 a STAT-RF-008 | Aprobado | Implementado | Pendiente |

Las pruebas de Odoo en `tests/test_progress_dashboard.py` cubren la entrada
principal, el historial corporal, la carga por sesión y el aislamiento del
panel para los tres roles de FitJourney.

## 5. Orden de desarrollo

1. Preparar la estructura del addon y la vista previa del panel.
2. Implementar la consulta de datos personales y conectar las gráficas corporales.
3. Conectar el selector y la progresión de carga por ejercicio.
4. Integrar Mi progreso como primera pantalla al abrir FitJourney.

