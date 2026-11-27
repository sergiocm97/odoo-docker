# FitJourney Activity — Especificación funcional

| Campo | Valor |
|---|---|
| Módulo técnico | `fitjourney_activity` |
| Nombre de producto | FitJourney Activity |
| Versión objetivo | Odoo 19 Community |
| Versión de la especificación | 0.2.14 |
| Estado | Aprobado para iniciar el desarrollo |

## Cómo leer este documento

Este archivo es la fuente de verdad del comportamiento esperado de
`fitjourney_activity`. La aparición de una característica en esta
especificación no implica que ya esté implementada.

Los requisitos y escenarios utilizarán uno de estos estados:

| Estado | Significado |
|---|---|
| Propuesto | Está descrito, pero todavía puede cambiar |
| Aprobado | Está suficientemente definido para comenzar el desarrollo |
| En desarrollo | Su implementación está en curso |
| Implementado | Existe código, pero falta completar su verificación |
| Verificado | Cumple sus escenarios y pruebas automatizadas |

Las palabras **debe**, **deberá** y **no podrá** expresan un comportamiento
obligatorio. **Podrá** describe una capacidad permitida y **se propone** indica
una decisión todavía abierta.

## 1. Propósito

`fitjourney_activity` gestionará las sesiones de actividad física realizadas
por los usuarios de FitJourney. Cada actividad pertenecerá siempre a un perfil
de `fitjourney_core` y podrá contener uno o varios bloques de trabajo.

El módulo utilizará un modelo deliberadamente sencillo:

- Una cabecera para los datos comunes de la actividad.
- Líneas con las magnitudes disponibles para cada bloque de trabajo.
- Un catálogo configurable de tipos de actividad.
- Un catálogo de ejercicios relacionado con los tipos compatibles.

Una línea no representará necesariamente una serie individual. Representará un
bloque homogéneo en el que se repiten las mismas condiciones. Por ejemplo,
cuatro series de doce repeticiones con sesenta kilogramos se registrarán en una
sola línea.

El módulo almacenará datos de actividad y rendimiento deportivo. No realizará
diagnósticos médicos ni transformará sus resultados en recomendaciones
clínicas.

## 2. Alcance

### 2.1. Incluido en la primera versión

- Catálogo configurable de tipos de actividad.
- Catálogo configurable de ejercicios.
- Relación Many2many entre ejercicios y tipos compatibles.
- Registro manual de actividades asociadas obligatoriamente a un perfil.
- Registro de bloques de fuerza, resistencia o cardio mediante líneas.
- Visibilidad de columnas adaptada al tipo de actividad.
- Cálculo del volumen de entrenamiento.
- Cálculo del ritmo medio.
- Cálculo de la velocidad media.
- Consulta cronológica de actividades y preparación para análisis.
- Procedencia manual o importada y referencia externa para futuras
  integraciones.
- Privacidad por propietario y acceso transversal mediante el rol explícito de
  administración de datos definido en `fitjourney_core`.

### 2.2. Fuera del alcance inicial

- Modelos dinámicos de definiciones o valores de medida.
- Un modelo independiente por cada serie.
- Planes, rutinas o calendarios de entrenamiento.
- Integraciones concretas con relojes, dispositivos o proveedores externos.
- Recorridos GPS o ficheros de geolocalización.
- Conversiones entre sistemas de unidades.
- Recomendaciones automáticas o generación mediante inteligencia artificial.
- Gestión nutricional.
- Gestión de gimnasios, socios, cuotas o facturación.

## 3. Glosario

| Término | Definición en FitJourney Activity |
|---|---|
| Actividad | Sesión concreta realizada por un perfil en una fecha determinada |
| Tipo de actividad | Modalidad configurable, como carrera, ciclismo o gimnasio |
| Ejercicio | Movimiento o trabajo reutilizable, como press de banca, sentadilla o plancha |
| Línea de actividad | Bloque homogéneo de trabajo dentro de una actividad |
| Serie | Repetición estructurada de un bloque de trabajo |
| Repeticiones | Número de ejecuciones realizadas en cada serie |
| Volumen | Resultado de multiplicar series, repeticiones y peso |
| Ritmo | Tiempo empleado por unidad de distancia, expresado inicialmente en min/km |

## 4. Actores y privacidad

### 4.1. Usuario de FitJourney

- Registra y consulta exclusivamente sus propias actividades.
- Añade los bloques de trabajo realizados.
- Selecciona ejercicios compatibles con el tipo de actividad.
- Consulta su histórico y su evolución.

### 4.2. Responsable de FitJourney

- Configura tipos de actividad y ejercicios.
- Relaciona ejercicios con sus tipos compatibles.
- No obtiene por defecto acceso transversal a actividades personales.
- No hereda acceso a datos personales por pertenecer al grupo Manager.

### 4.3. Administrador de datos de FitJourney

- Conserva las capacidades de configuración del responsable.
- Puede consultar y gestionar transversalmente actividades y líneas mediante
  el grupo explícito definido en `fitjourney_core`.

### 4.4. Administrador técnico de Odoo

- Instala y mantiene el addon y sus dependencias.
- Su función técnica no sustituye a los permisos funcionales de FitJourney.

## 5. Modelo funcional

El dominio inicial estará formado por cuatro modelos:

```text
fitjourney.profile
└── fitjourney.activity
    └── fitjourney.activity.line
        └── fitjourney.exercise (opcional)

fitjourney.activity.type
        ▲
        │ Many2many
        ▼
fitjourney.exercise
```

Las relaciones serán:

- Un perfil tendrá varias actividades.
- Una actividad pertenecerá a un único perfil.
- Una actividad tendrá varias líneas.
- Una línea pertenecerá a una única actividad.
- Una línea podrá identificar un ejercicio.
- Un ejercicio podrá utilizarse en varios tipos de actividad.
- Un tipo de actividad podrá admitir varios ejercicios.
- Un mismo ejercicio podrá aparecer varias veces en una misma actividad.

La relación Many2many utilizará una tabla relacional técnica, pero no requerirá
un quinto modelo funcional mientras no necesite atributos propios.

## 6. Requisitos funcionales

### ACT-RF-001 — Actividad asociada a un perfil

Toda actividad deberá estar asociada obligatoriamente a un
`fitjourney.profile`. La cabecera contendrá, como mínimo:

- Nombre interno generado automáticamente.
- Perfil propietario.
- Tipo de actividad.
- Fecha y hora de inicio.
- Procedencia.
- Referencia externa opcional.
- Notas opcionales.
- Líneas de actividad.

La actividad no tendrá un ciclo de estados. Para guardarla deberá contener al
menos una línea válida y cumplir directamente todas las validaciones
aplicables.

### ACT-RF-002 — Tipos de actividad configurables

Los tipos de actividad se almacenarán como registros configurables, no como una
selección Python cerrada. Cada tipo contendrá al menos:

- Nombre.
- Código técnico único y estable.
- Estado activo o archivado.
- Secuencia.
- Indicación de si requiere seleccionar ejercicios.
- Ejercicios compatibles.
- Indicadores de las columnas que deben mostrarse en las líneas.

Los indicadores iniciales de presentación serán:

- Series.
- Repeticiones.
- Peso.
- Duración.
- Distancia.
- Desnivel positivo.
- Frecuencia cardiaca.
- Volumen.
- Ritmo.
- Velocidad.

Estos indicadores controlarán la interfaz, pero no crearán ni eliminarán campos
de la base de datos.

La primera versión podrá proporcionar tipos iniciales para gimnasio, carrera y
ciclismo sin impedir que un responsable cree otros.

### ACT-RF-003 — Catálogo de ejercicios

Los ejercicios se almacenarán como registros configurables. Cada ejercicio
contendrá:

- Nombre.
- Estado activo o archivado.
- Descripción o instrucciones opcionales.
- Tipos de actividad compatibles.

Los tipos compatibles se editarán en el formulario del ejercicio mediante un
campo Many2many presentado con etiquetas.

Ejemplo:

```text
Press de banca      → Gimnasio
Sentadilla          → Gimnasio
Carrera en cinta    → Gimnasio, Carrera
Bicicleta estática  → Gimnasio, Ciclismo
```

El tipo de actividad podrá mostrar la relación inversa de ejercicios utilizando
la misma tabla relacional, sin introducir otro modelo funcional.

### ACT-RF-004 — Línea como bloque homogéneo

`fitjourney.activity.line` representará un bloque de trabajo cuyos valores se
mantienen constantes. Contendrá inicialmente:

- Actividad.
- Secuencia.
- Ejercicio opcional.
- Número de series.
- Repeticiones por serie.
- Peso en kilogramos.
- Duración total del bloque en segundos.
- Distancia total del bloque en kilómetros.
- Desnivel positivo acumulado del bloque en metros.
- Frecuencia cardiaca media en pulsaciones por minuto.
- Volumen total calculado.
- Ritmo medio calculado.
- Velocidad media calculada.
- Notas opcionales.

Una línea de fuerza podrá representar varias series iguales:

```text
Press de banca | 4 series | 12 repeticiones | 60 kg
```

Cuando cambie el peso, las repeticiones o cualquier otra condición relevante,
se añadirá otra línea para el mismo ejercicio:

```text
Press de banca | 2 series | 12 repeticiones | 60 kg
Press de banca | 2 series | 10 repeticiones | 65 kg
Press de banca | 1 serie  |  8 repeticiones | 70 kg
```

No existirá una restricción única por actividad y ejercicio. La secuencia
conservará el orden de ejecución.

### ACT-RF-005 — Ejercicio opcional o requerido

El ejercicio de la línea será obligatorio cuando el tipo de actividad indique
que trabaja con ejercicios. En los tipos de cardio general podrá permanecer
vacío.

Cuando se seleccione un ejercicio, el dominio deberá limitar los resultados a
los ejercicios relacionados con el tipo de la actividad.

Ejemplo:

- Gimnasio mostrará press de banca, sentadilla o plancha.
- Carrera no ofrecerá ejercicios salvo que se hayan relacionado expresamente.
- Un ejercicio archivado no podrá seleccionarse en actividades nuevas.

### ACT-RF-006 — Volumen de entrenamiento

El volumen de una línea se calculará mediante:

`volumen = series × repeticiones por serie × peso`

Ejemplo:

```text
4 series × 12 repeticiones × 60 kg = 2.880 kg
```

El volumen será de solo lectura y se almacenará para facilitar búsquedas,
agrupaciones y gráficas. Permanecerá vacío o en cero cuando falte alguna entrada
necesaria.

Cuando un ejercicio aparezca en varias líneas, su volumen total dentro de la
actividad será la suma del volumen de esas líneas:

```text
Press de banca | 2 × 12 × 60 kg = 1.440 kg
Press de banca | 2 × 10 × 65 kg = 1.300 kg
                                  --------
Volumen total                     2.740 kg
```

La suma por ejercicio se obtendrá inicialmente mediante vistas de análisis; no
se duplicará como un campo almacenado en la cabecera.

### ACT-RF-007 — Ritmo y velocidad

La duración de la línea se almacenará en segundos y representará la duración
total del bloque. La distancia se almacenará en kilómetros y representará la
distancia total del bloque.

El ritmo se calculará mediante:

`ritmo (min/km) = (duración (segundos) / 60) / distancia (km)`

Ejemplo:

```text
Duración: 2.880 segundos
Distancia: 10 kilómetros
Ritmo: 4,8 min/km = 04:48 min/km
```

El valor se almacenará como minutos decimales por kilómetro para permitir
cálculos, filtros y gráficas. En las vistas se presentará en formato sexagesimal
`m:ss` mediante el widget `float_time`; por ejemplo, el valor `6,9` se mostrará
como `6:54 min/km`.

La velocidad media se calculará mediante:

`velocidad (km/h) = distancia (km) / (duración (segundos) / 3.600)`

El ritmo y la velocidad serán de solo lectura. Permanecerán vacíos cuando la
duración o la distancia no sean positivas.

### ACT-RF-008 — Campos fijos y visibilidad dinámica

Todas las magnitudes iniciales existirán como campos de
`fitjourney.activity.line`. El tipo de actividad decidirá qué columnas se
presentan al usuario.

Configuración orientativa:

| Tipo | Ejercicio | Series | Repeticiones | Peso | Duración | Distancia | Desnivel + | FC | Volumen | Ritmo | Velocidad |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gimnasio | Sí | Sí | Sí | Sí | No | No | No | No | Sí | No | No |
| Carrera | No | No | No | No | Sí | Sí | Sí | Sí | No | Sí | No |
| Ciclismo | No | No | No | No | Sí | Sí | Sí | Sí | No | No | Sí |

La ocultación o el modo de solo lectura en XML mejorará la experiencia de
usuario, pero las reglas de integridad importantes también se comprobarán en
Python.

Añadir una magnitud completamente nueva requerirá ampliar el modelo, las vistas
y sus pruebas. Esta limitación se acepta para mantener una arquitectura clara y
proporcionada al alcance actual.

### ACT-RF-009 — Formulario de actividad

El formulario será único para todos los tipos. Los datos comunes aparecerán en
la cabecera y las líneas se editarán en una página llamada **Detalle**.

Ejemplo para carrera:

```text
┌────────────────────────────────────────────────────┐
│ Actividad: Carrera                                  │
├────────────────────────────────────────────────────┤
│ Perfil: Sergio                                     │
│ Tipo: Carrera                                      │
│ Fecha: 25/10/2026                                  │
├────────────────────────────────────────────────────┤
│ [ Detalle ] [ Notas ]                              │
│                                                    │
│ Duración       Distancia       Ritmo       FC media│
│ ────────────────────────────────────────────────── │
│ 00:48:00       10,00 km        04:48       152 ppm │
└────────────────────────────────────────────────────┘
```

Ejemplo para gimnasio:

```text
┌───────────────────────────────────────────────────────────────┐
│ Actividad: Gimnasio                                           │
├───────────────────────────────────────────────────────────────┤
│ Perfil: Sergio                                               │
│ Tipo: Gimnasio                                               │
│ Fecha: 25/10/2026                                            │
├───────────────────────────────────────────────────────────────┤
│ [ Detalle ] [ Notas ]                                        │
│                                                              │
│ Ejercicio          Series   Reps/serie   Peso       Volumen   │
│ ───────────────────────────────────────────────────────────── │
│ Press de banca        4         12        60 kg      2.880 kg │
│ Press de banca        2          8        70 kg      1.120 kg │
└───────────────────────────────────────────────────────────────┘
```

Las páginas o columnas no crearán formularios distintos por modalidad. La misma
vista se adaptará mediante los indicadores del tipo seleccionado.

### ACT-RF-010 — Cambio del tipo de actividad

Mientras la actividad no tenga líneas, el usuario podrá cambiar libremente su
tipo. Si ya contiene líneas, el cambio no podrá ocultar, invalidar o
reinterpretar silenciosamente sus valores.

La primera implementación deberá bloquear el cambio de tipo cuando existan
líneas. El usuario podrá eliminarlas explícitamente antes de cambiarlo.

### ACT-RF-011 — Validación y consistencia

El sistema deberá impedir:

- Actividades sin perfil o sin tipo.
- Guardar una actividad sin líneas.
- Líneas sin actividad.
- Series o repeticiones negativas.
- Peso, duración, distancia, desnivel positivo o frecuencia cardiaca negativos.
- Series con valor cero cuando se utilicen métricas de fuerza.
- Seleccionar un ejercicio incompatible con el tipo de actividad.
- Dejar el ejercicio vacío cuando el tipo lo requiera.
- Divisiones por cero en el cálculo de ritmo o velocidad.
- Introducción manual en volumen, ritmo o velocidad.
- Pérdida silenciosa de líneas al cambiar el tipo.

Una línea deberá contener al menos una magnitud significativa además de su
identidad. Las validaciones estructurales evitarán errores evidentes, pero no
emitirán juicios médicos o deportivos sobre el rendimiento.

### ACT-RF-012 — Procedencia e importaciones futuras

La actividad identificará inicialmente su procedencia como manual o importada.
Podrá conservar una referencia externa para reconocer el registro de origen y
evitar duplicados.

La primera versión no dependerá de un proveedor concreto. Cada integración
futura deberá residir en un addon separado y transformar sus datos a
`fitjourney.activity` y `fitjourney.activity.line`.

No se creará inicialmente un modelo independiente de proveedor o procedencia.

### ACT-RF-013 — Consulta y análisis

El usuario podrá consultar actividades por fecha y tipo. Las líneas
permitirán analizar, entre otros:

- Peso máximo por ejercicio y fecha.
- Volumen total por ejercicio y actividad.
- Evolución de repeticiones y carga.
- Distancia y duración.
- Desnivel positivo acumulado.
- Evolución del ritmo.
- Evolución de la velocidad.

La línea accederá al perfil, fecha y tipo mediante `activity_id`. No se
duplicarán inicialmente como campos relacionados almacenados.

Si una vista pivot, gráfica o una necesidad de rendimiento demuestra que esos
campos son necesarios, podrán añadirse posteriormente de forma justificada.

### ACT-RF-014 — Privacidad y permisos

Los usuarios solamente podrán consultar y modificar actividades pertenecientes
a su perfil. La misma propiedad se aplicará a las líneas recorriendo
`activity_id.profile_id`.

El Responsable de FitJourney podrá mantener los catálogos de tipos y ejercicios
sin obtener acceso transversal a actividades personales.

El Administrador de datos conservará el acceso transversal explícito definido
por `fitjourney_core`.

Las ACL y reglas de registro deberán probar de forma independiente:

- Actividades propias y ajenas.
- Líneas propias y ajenas.
- Catálogos globales.
- Acceso del responsable.
- Acceso del administrador de datos.

### ACT-RF-015 — Integridad histórica

Archivar un tipo o un ejercicio impedirá utilizarlo en registros nuevos, pero
no eliminará ni invalidará actividades históricas.

Las modificaciones de los indicadores visuales de un tipo no borrarán valores
existentes. Los cálculos almacenados deberán poder recomputarse desde sus
entradas.

### ACT-RF-016 — Nombre interno secuencial

Al guardar una actividad nueva, el sistema compondrá automáticamente su campo
`name` mediante una secuencia global de Odoo con código técnico
`fitjourney.activity`.

La secuencia utilizará el prefijo `AC` y cinco posiciones numéricas. Los
primeros valores serán `AC00001`, `AC00002` y `AC00003`.

El nombre será obligatorio, único, de solo lectura y no se copiará al duplicar
una actividad. Una copia recibirá el siguiente valor disponible. La secuencia
será estándar y podrá contener saltos si una transacción consume un número y
posteriormente se revierte.

## 7. Decisiones de arquitectura

### 7.1. Dependencias entre addons

`fitjourney_activity` dependerá directamente de `fitjourney_core` para
utilizar el perfil y sus grupos de seguridad. No dependerá del agregador
`fitjourney`, evitando dependencias circulares.

El agregador podrá depender de `fitjourney_activity` cuando se decida incluir
este dominio en la instalación completa.

### 7.2. Cuatro modelos funcionales

La primera versión se limitará a:

1. `fitjourney.activity.type`.
2. `fitjourney.exercise`.
3. `fitjourney.activity`.
4. `fitjourney.activity.line`.

No se introducirán modelos para definiciones de medida, configuración de
medidas, ejercicios realizados, series o valores de serie.

### 7.3. Línea como unidad de registro

La línea combina el ejercicio opcional y las magnitudes del bloque. Esta
decisión evita repetir una línea por cada serie idéntica y conserva la
posibilidad de registrar diferentes cargas creando varias líneas para el mismo
ejercicio.

### 7.4. Relación tipo–ejercicio

La compatibilidad se representará mediante un Many2many. No tendrá un modelo
intermedio explícito porque la relación inicial no necesita atributos como
prioridad, obligatoriedad o fechas de vigencia.

Si en el futuro la relación necesitara datos propios, se evaluará entonces su
conversión en modelo explícito.

### 7.5. Campos fijos frente a medidas dinámicas

Las magnitudes se implementarán como campos conocidos en la línea. Esta decisión
facilita formularios, importaciones, cálculos y análisis, a cambio de requerir
una ampliación de código cuando se incorpore una magnitud nueva.

### 7.6. Sin duplicación anticipada

`fitjourney.activity.line` no repetirá inicialmente perfil, fecha ni tipo como
campos relacionados almacenados. Estos datos se alcanzarán mediante
`activity_id`.

La desnormalización solo se realizará ante una necesidad funcional o de
rendimiento comprobada.

### 7.7. Unidades canónicas iniciales

Las unidades internas serán:

- Kilogramos para peso y volumen.
- Segundos para duración.
- Kilómetros para distancia.
- Metros para desnivel positivo acumulado.
- Pulsaciones por minuto para frecuencia cardiaca.
- Minutos decimales por kilómetro para ritmo.
- Kilómetros por hora para velocidad.

La presentación podrá formatear duración y ritmo sin modificar su valor
canónico. La primera versión no realizará conversiones de unidad.

## 8. Documentación de modelos

### 8.1. `fitjourney.activity.type`

Catálogo global de modalidades. Determina si las líneas requieren ejercicio,
qué ejercicios son compatibles y qué columnas deben mostrarse.

Características principales:

- Configurable y archivable.
- Código técnico único.
- Relación Many2many con ejercicios.
- Indicadores de presentación.
- No contiene datos personales.

### 8.2. `fitjourney.exercise`

Catálogo global de ejercicios reutilizables. Indica en qué tipos de actividad
puede seleccionarse.

Características principales:

- Configurable y archivable.
- Tipos compatibles mostrados como etiquetas.
- No contiene resultados ni datos personales.

### 8.3. `fitjourney.activity`

Cabecera de una sesión concreta y raíz de propiedad de sus datos. Siempre
pertenece a un perfil y agrupa sus líneas.

Características principales:

- Nombre interno único generado mediante `ir.sequence`.
- Perfil obligatorio.
- Tipo y fecha obligatorios.
- Procedencia.
- Referencia externa opcional.
- Relación One2many con líneas.
- Aplicación de privacidad por propietario.

### 8.4. `fitjourney.activity.line`

Bloque homogéneo de trabajo dentro de una actividad. Combina un ejercicio
opcional con las magnitudes introducidas y calculadas.

Características principales:

- Pertenece obligatoriamente a una actividad.
- Puede repetir el mismo ejercicio en varias líneas.
- Agrupa varias series idénticas.
- Calcula volumen, ritmo y velocidad.
- No duplica perfil, fecha ni tipo.
- Hereda su propiedad y privacidad desde la actividad.

## 9. Escenarios de aceptación

### EA-001 — Bloque de fuerza con series idénticas

1. El usuario crea una actividad de tipo Gimnasio.
2. Añade una línea de Press de banca.
3. Indica cuatro series, doce repeticiones y sesenta kilogramos.
4. Guarda la línea.

Resultado esperado: existe una sola línea y su volumen calculado es
2.880 kilogramos.

### EA-002 — Diferentes bloques del mismo ejercicio

1. El usuario crea una actividad de gimnasio.
2. Registra Press de banca con dos series de doce repeticiones a sesenta
   kilogramos.
3. Añade otra línea de Press de banca con dos series de diez repeticiones a
   sesenta y cinco kilogramos.

Resultado esperado: ambas líneas son válidas, conservan su orden y el volumen
total analizable del ejercicio es 2.740 kilogramos.

### EA-003 — Registro de una carrera

1. El usuario crea una actividad de tipo Carrera.
2. Añade una línea con 2.880 segundos y 10 kilómetros.
3. Guarda la actividad.

Resultado esperado: el ritmo calculado es 4,8 minutos por kilómetro y se
muestra como `04:48 min/km`.

### EA-004 — Ejercicios compatibles

1. Press de banca está relacionado con Gimnasio, pero no con Carrera.
2. El usuario edita una actividad de tipo Carrera.
3. Intenta seleccionar Press de banca.

Resultado esperado: el ejercicio no aparece en el selector y el servidor
rechaza igualmente una asignación incompatible.

### EA-005 — Visibilidad según el tipo

1. El usuario abre una actividad de Carrera.
2. Consulta la página Detalle.
3. Abre después una actividad de Gimnasio.

Resultado esperado: Carrera muestra duración, distancia, ritmo y frecuencia
cardiaca; Gimnasio muestra ejercicio, series, repeticiones, peso y volumen.

### EA-006 — Cambio seguro de tipo

1. El usuario crea una actividad de Carrera con una línea.
2. Intenta cambiar su tipo a Ciclismo.

Resultado esperado: el sistema bloquea el cambio hasta que el usuario elimine
explícitamente las líneas.

### EA-007 — Aislamiento entre usuarios

1. Dos usuarios disponen de perfiles y actividades diferentes.
2. El primer usuario intenta consultar la actividad o las líneas del segundo.

Resultado esperado: las reglas de registro impiden la consulta en ambos
modelos.

### EA-008 — Integridad histórica

1. Se guarda una actividad que utiliza Press de banca.
2. El responsable archiva posteriormente el ejercicio.

Resultado esperado: el ejercicio deja de estar disponible para nuevas líneas,
pero continúa visible en la actividad histórica.

### EA-009 — Nombre interno automático

1. El usuario crea y guarda la primera actividad.
2. El sistema consume la secuencia de actividades.
3. El usuario duplica la actividad creada.

Resultado esperado: la primera actividad recibe `AC00001` y la copia recibe el
siguiente valor disponible, sin reutilizar el nombre original.

## 10. Matriz de trazabilidad

| Requisito | Estado funcional | Implementación | Verificación |
|---|---|---|---|
| ACT-RF-001 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-002 | Aprobado | Implementado | Pendiente |
| ACT-RF-003 | Aprobado | Implementado | Pendiente |
| ACT-RF-004 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-005 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-006 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-007 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-008 | Aprobado | Implementado | Pendiente |
| ACT-RF-009 | Aprobado | Implementado | Pendiente |
| ACT-RF-010 | Aprobado | Pendiente | Pendiente |
| ACT-RF-011 | Aprobado | Pendiente | Pendiente |
| ACT-RF-012 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-013 | Aprobado | En desarrollo | Pendiente |
| ACT-RF-014 | Aprobado | Implementado | Pendiente |
| ACT-RF-015 | Aprobado | Pendiente | Pendiente |
| ACT-RF-016 | Aprobado | Implementado | Pendiente |

## 11. Orden de desarrollo

El desarrollo se realizará en incrementos separados:

1. Estructura instalable del addon.
2. Modelos `fitjourney.activity` y `fitjourney.activity.line` con sus cálculos.
3. Modelo `fitjourney.activity.type` y relación con la actividad.
4. Modelo `fitjourney.exercise`, relación Many2many y relación con la línea.
5. Restricciones e integridad.
6. ACL y reglas de registro.
7. Datos iniciales.
8. Vistas de configuración.
9. Vistas de actividad y líneas.
10. Acciones y menús.
11. Pruebas automatizadas.

Cada incremento actualizará su trazabilidad y no se marcará como verificado
hasta ejecutar correctamente sus pruebas en Odoo 19 Community.
