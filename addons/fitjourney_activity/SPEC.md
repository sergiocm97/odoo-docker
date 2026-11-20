# FitJourney Activity — Especificación funcional

| Campo | Valor |
|---|---|
| Módulo técnico | `fitjourney_activity` |
| Nombre de producto | FitJourney Activity |
| Versión objetivo | Odoo 19 Community |
| Versión de la especificación | 0.1.0 |
| Estado | Aprobado para iniciar el desarrollo |

## Cómo leer este documento

Este archivo es la fuente de verdad del comportamiento esperado de
`fitjourney_activity`. La aparición de una característica en esta especificación
no implica que ya esté implementada.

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

`fitjourney_activity` gestionará las sesiones de actividad física realizadas por
los usuarios de FitJourney. Cada sesión pertenecerá siempre a un perfil de
`fitjourney_core` y podrá registrarse manualmente o proceder, en versiones
posteriores, de una importación externa.

El módulo deberá representar actividades de naturaleza diferente sin convertir
la sesión en un modelo con numerosos campos opcionales. Para ello separará:

- Los datos comunes de cualquier sesión.
- Las medidas configuradas para cada tipo de actividad.
- Los ejercicios realizados dentro de una sesión cuando sean aplicables.
- Las series y sus medidas específicas.

El módulo almacenará datos de actividad y rendimiento deportivo. No realizará
diagnósticos médicos ni convertirá sus resultados en recomendaciones clínicas.

## 2. Alcance

### 2.1. Incluido en la primera versión

- Catálogo configurable de tipos de actividad.
- Catálogo reutilizable de definiciones de medida.
- Configuración de las medidas aplicables a cada tipo de actividad.
- Registro manual de sesiones siempre asociadas a un perfil.
- Generación automática de las líneas de medida al seleccionar un tipo.
- Medidas manuales y medidas derivadas mediante cálculos controlados.
- Catálogo configurable de ejercicios.
- Registro de ejercicios realizados dentro de una sesión.
- Registro de series y de las medidas utilizadas por cada ejercicio.
- Consulta cronológica de actividades y preparación de datos para análisis.
- Procedencia manual o importada y referencia externa para futuras
  integraciones.
- Privacidad por propietario y acceso transversal mediante el rol explícito de
  administración de datos definido en `fitjourney_core`.

### 2.2. Fuera del alcance inicial

- Integraciones concretas con relojes, dispositivos o proveedores externos.
- Almacenamiento de recorridos GPS o ficheros de geolocalización.
- Planes, rutinas o calendarios de entrenamiento.
- Recomendaciones automáticas o generación mediante inteligencia artificial.
- Gestión nutricional.
- Gestión de gimnasios, socios, cuotas o facturación.
- Definición de fórmulas arbitrarias mediante código introducido por usuarios.

## 3. Glosario

| Término | Definición en FitJourney Activity |
|---|---|
| Actividad | Sesión concreta realizada por un perfil en una fecha determinada |
| Tipo de actividad | Configuración reutilizable que identifica modalidades como carrera, ciclismo o gimnasio |
| Definición de medida | Concepto reutilizable que establece qué se mide, su código técnico y su unidad |
| Configuración de medida | Relación que indica que una definición se utiliza en un tipo de actividad o ejercicio |
| Medida de actividad | Valor concreto registrado o calculado dentro de una sesión |
| Ejercicio | Movimiento o trabajo configurable, como press de banca, sentadilla o plancha |
| Ejercicio realizado | Aparición de un ejercicio dentro de una actividad concreta |
| Serie | Bloque de trabajo de un ejercicio realizado |
| Medida de serie | Valor concreto asociado a una serie, como peso, repeticiones o duración |

## 4. Actores y privacidad

### 4.1. Usuario de FitJourney

- Registra y consulta exclusivamente sus propias actividades.
- Introduce las medidas manuales requeridas por el tipo de actividad.
- Añade ejercicios y series cuando el tipo de actividad lo permita.
- Consulta su histórico y su evolución.

### 4.2. Responsable de FitJourney

- Configura catálogos de tipos, medidas y ejercicios.
- No obtiene por defecto acceso transversal a las actividades personales.
- No hereda acceso a datos personales por pertenecer al grupo Manager.

### 4.3. Administrador de datos de FitJourney

- Conserva las capacidades de configuración del responsable.
- Puede consultar y gestionar transversalmente las sesiones y sus registros
  dependientes mediante el grupo explícito definido en `fitjourney_core`.

### 4.4. Administrador técnico de Odoo

- Instala y mantiene el addon y sus dependencias.
- Su función técnica no sustituye a los permisos funcionales de FitJourney.

## 5. Modelo funcional

```text
fitjourney.profile
└── fitjourney.activity
    ├── fitjourney.activity.measure
    └── fitjourney.activity.exercise
        └── fitjourney.activity.set
            └── fitjourney.activity.set.measure
```

La configuración reutilizable se mantendrá separada de los datos personales:

```text
fitjourney.activity.measure.type
├── fitjourney.activity.type.measure
│   └── fitjourney.activity.type
└── configuración de medidas de ejercicio
    └── fitjourney.exercise
```

## 6. Requisitos funcionales

### ACT-RF-001 — Sesión asociada a un perfil

Toda actividad deberá estar asociada obligatoriamente a un
`fitjourney.profile`. Contendrá, como mínimo:

- Perfil propietario.
- Tipo de actividad.
- Fecha y hora de inicio.
- Estado.
- Procedencia.
- Notas opcionales.

Los estados iniciales serán borrador, completada y cancelada. Una actividad en
borrador podrá conservar información incompleta; al completarla se aplicarán
todas las validaciones funcionales.

### ACT-RF-002 — Tipos de actividad configurables

Los tipos de actividad se almacenarán como registros configurables, no como una
selección Python cerrada. Un tipo contendrá al menos:

- Nombre.
- Código técnico único y estable.
- Estado activo o archivado.
- Indicación de si permite registrar ejercicios.
- Orden de presentación.
- Configuración de medidas aplicables.

La primera versión podrá proporcionar datos iniciales para carrera, ciclismo y
gimnasio, sin impedir que un responsable cree otros tipos.

### ACT-RF-003 — Catálogo de definiciones de medida

Las definiciones de medida serán reutilizables entre diferentes tipos de
actividad y ejercicios. Cada definición contendrá:

- Nombre funcional.
- Código técnico único y no traducible.
- Tipo de dato admitido.
- Unidad de almacenamiento y presentación.
- Modo manual o calculado.
- Tipo de cálculo controlado cuando sea una medida derivada.
- Estado activo o archivado.

Los cálculos y las relaciones entre medidas utilizarán el código técnico, nunca
el nombre visible ni su traducción.

El catálogo inicial deberá contemplar, al menos, duración, distancia, ritmo,
velocidad, frecuencia cardiaca, desnivel, peso y repeticiones. La presencia de
una definición en el catálogo no implica que se muestre en todas las
actividades.

### ACT-RF-004 — Configuración de medidas por tipo de actividad

Cada tipo de actividad configurará qué definiciones de medida utiliza. La línea
de configuración indicará:

- Definición de medida.
- Orden de presentación.
- Si es obligatoria para completar la actividad.
- Si el usuario puede introducirla manualmente.
- Si se obtiene mediante un cálculo controlado.

Ejemplo inicial para carrera:

| Medida | Obligatoria | Introducción | Cálculo |
|---|---:|---|---|
| Duración total | Sí | Manual | — |
| Distancia | Sí | Manual | — |
| Ritmo medio | No | Solo lectura | Ritmo |
| Frecuencia cardiaca media | No | Manual | — |

Ejemplo inicial para ciclismo:

| Medida | Obligatoria | Introducción | Cálculo |
|---|---:|---|---|
| Duración total | Sí | Manual | — |
| Distancia | Sí | Manual | — |
| Velocidad media | No | Solo lectura | Velocidad media |
| Desnivel | No | Manual | — |

### ACT-RF-005 — Generación de medidas de la actividad

Al seleccionar un tipo de actividad, el sistema preparará automáticamente una
línea `fitjourney.activity.measure` por cada medida configurada en el tipo.

La generación deberá producir el mismo resultado desde el formulario, una
creación ORM o una importación. Un `onchange` podrá mejorar la respuesta visual,
pero no será la única garantía de creación.

No podrá existir más de una línea para la misma combinación de actividad y
definición de medida.

Si se cambia el tipo mientras todas las líneas generadas están vacías, el
sistema podrá sustituirlas por la nueva configuración. Si alguna línea contiene
un valor, el cambio no podrá eliminar información silenciosamente y deberá
bloquearse hasta que el usuario realice una acción explícita de limpieza.

Las modificaciones posteriores en la configuración de un tipo no deberán
alterar silenciosamente actividades históricas ya completadas.

### ACT-RF-006 — Medidas manuales y calculadas

Una línea manual permitirá introducir el valor compatible con su definición.
Una línea calculada será de solo lectura y obtendrá su valor a partir de otras
medidas de la misma actividad.

La implementación distinguirá conceptualmente entre:

- Valor introducido.
- Valor calculado.
- Valor efectivo utilizado para consultas e informes.

Los cálculos disponibles serán una selección controlada implementada por el
módulo. No se evaluarán expresiones Python ni fórmulas arbitrarias almacenadas
en la base de datos.

Los cálculos iniciales serán:

- Ritmo medio a partir de duración y distancia.
- Velocidad media a partir de distancia y duración.
- Volumen de una serie a partir de peso y repeticiones.
- Repetición máxima estimada cuando la especificación del cálculo sea aprobada.

Una medida calculada quedará vacía si faltan sus entradas o si estas no
permiten un resultado válido. Los valores derivados destinados a búsquedas,
agrupaciones o gráficas deberán almacenarse mediante mecanismos ORM
recalculables.

### ACT-RF-007 — Cálculo del ritmo medio

El ritmo medio utilizará una duración almacenada en segundos y una distancia
almacenada en kilómetros:

`ritmo (segundos/km) = duración (segundos) / distancia (km)`

Ejemplo:

```text
Duración: 2.880 segundos
Distancia: 10 kilómetros
Ritmo: 288 segundos/km = 04:48 min/km
```

El ritmo se mostrará al usuario en formato `min/km`. Permanecerá vacío cuando
la duración no sea positiva, la distancia no sea positiva o falte alguna de
las dos medidas.

La dependencia del cálculo se establecerá sobre los valores de las líneas de
la misma actividad identificadas por los códigos técnicos `duration` y
`distance`. El cálculo no dependerá de sus etiquetas visibles.

La primera versión no encadenará una medida calculada como entrada de otra
medida calculada. Una ampliación futura deberá definir expresamente un grafo y
un orden de dependencias antes de permitir cálculos encadenados.

### ACT-RF-008 — Catálogo de ejercicios

Los ejercicios se almacenarán como registros configurables. Cada ejercicio
contendrá al menos:

- Nombre.
- Código técnico único.
- Estado activo o archivado.
- Descripción o instrucciones opcionales.
- Configuración de las medidas utilizadas por sus series.

Las medidas de un ejercicio no se limitarán a peso y repeticiones. Diferentes
ejercicios podrán utilizar configuraciones distintas:

| Ejercicio | Medidas de serie |
|---|---|
| Press de banca | Peso y repeticiones |
| Dominadas | Repeticiones y peso adicional opcional |
| Plancha | Duración |
| Cinta de correr | Duración y distancia |

### ACT-RF-009 — Ejercicios realizados

Una actividad cuyo tipo permita ejercicios podrá contener líneas
`fitjourney.activity.exercise`. Cada línea representará la realización de un
ejercicio del catálogo dentro de una sesión concreta y contendrá:

- Actividad.
- Ejercicio.
- Secuencia.
- Notas opcionales.
- Series realizadas.

No se utilizará una relación directa Many2many entre actividad y ejercicio,
porque la aparición del ejercicio necesita identidad, orden, observaciones y
series propias.

### ACT-RF-010 — Series y medidas de serie

Cada ejercicio realizado podrá contener varias series ordenadas. La serie será
el agrupador de los valores registrados en un mismo bloque de trabajo.

Ejemplo:

```text
Press de banca
├── Serie 1
│   ├── Peso: 60 kg
│   └── Repeticiones: 10
└── Serie 2
    ├── Peso: 65 kg
    └── Repeticiones: 8
```

Al crear una serie se prepararán las medidas configuradas en el ejercicio. Las
medidas obligatorias se validarán al completar la actividad. Los registros
dependientes de una actividad se eliminarán en cascada cuando se elimine
legítimamente su actividad propietaria.

### ACT-RF-011 — Presentación en el formulario

El formulario de actividad será único y se adaptará a la configuración del
tipo seleccionado. Los datos comunes aparecerán en la cabecera o zona principal
y el contenido específico se organizará inicialmente en estas páginas:

```text
┌────────────────────────────────────────────────────┐
│ Actividad: Carrera                  Estado: Borrador│
├────────────────────────────────────────────────────┤
│ Perfil: Sergio                                     │
│ Tipo: Carrera                                      │
│ Fecha: 25/10/2026                                  │
├────────────────────────────────────────────────────┤
│ [ Mediciones ] [ Ejercicios ] [ Notas ]            │
│                                                    │
│ Medición                   Valor       Unidad       │
│ ──────────────────────────────────────────────     │
│ Duración total             00:48:00                │
│ Distancia                  10,00       km           │
│ Ritmo medio                04:48       min/km       │
│ Frecuencia cardiaca        152         ppm          │
└────────────────────────────────────────────────────┘
```

- **Mediciones:** lista editable con nombre de medida, valor y unidad.
- **Ejercicios:** ejercicios realizados y acceso a sus series; solo será útil
  cuando el tipo permita ejercicios.
- **Notas:** observaciones de la sesión.
- **Importación:** información técnica de procedencia, restringida cuando
  corresponda.

En la página Mediciones:

- El usuario no elegirá libremente las líneas generadas por el tipo.
- El nombre y la unidad serán de solo lectura.
- Las medidas manuales permitirán editar el valor.
- Las medidas calculadas mostrarán un valor de solo lectura.
- El orden seguirá la configuración del tipo de actividad.

No se crearán formularios diferentes para carrera, ciclismo y gimnasio. Las
vistas especializadas o resúmenes visuales podrán añadirse después sin cambiar
el modelo de dominio.

### ACT-RF-012 — Procedencia e importaciones futuras

La actividad identificará inicialmente su procedencia como manual o importada.
Podrá conservar una referencia externa que permita reconocer el registro de
origen y evitar duplicados.

La primera versión no dependerá de un proveedor concreto. Cada integración
futura deberá residir en un addon separado y transformar sus datos al modelo
canónico de `fitjourney_activity`.

### ACT-RF-013 — Consulta y análisis

El usuario podrá consultar sus actividades por fecha, tipo y estado. La
estructura deberá permitir analizar posteriormente la evolución de un
ejercicio por perfil y fecha.

Para facilitar búsquedas, agrupaciones y gráficas, las medidas de serie podrán
exponer como campos relacionados almacenados el perfil, la fecha de actividad
y el ejercicio. Una capa estadística posterior podrá agregar por sesión:

- Peso máximo.
- Número de series.
- Máximo de repeticiones.
- Volumen total.
- Repetición máxima estimada.

Los datos detallados de las series seguirán siendo la fuente original; los
resultados agregados no deberán sustituirlos.

### ACT-RF-014 — Validación y consistencia

El sistema deberá impedir:

- Actividades sin perfil o sin tipo.
- Duplicidad de una medida dentro de una misma actividad o serie.
- Completar una actividad sin sus medidas obligatorias.
- Valores incompatibles con el tipo de dato o la unidad configurada.
- Divisiones por cero en medidas calculadas.
- Pérdida silenciosa de valores al cambiar el tipo de actividad o ejercicio.
- Introducción manual de valores en medidas exclusivamente calculadas.

Las validaciones estructurales no emitirán juicios médicos ni deportivos sobre
el rendimiento del usuario.

## 7. Decisiones de arquitectura

### 7.1. Dependencias entre addons

`fitjourney_activity` dependerá directamente de `fitjourney_core` para utilizar
el perfil y sus grupos de seguridad. No dependerá del agregador
`fitjourney`, evitando dependencias circulares.

El agregador podrá depender de `fitjourney_activity` cuando se decida incluir
este dominio en la instalación completa de FitJourney.

### 7.2. Modelo híbrido

`fitjourney.activity` contendrá exclusivamente campos estructurales comunes.
Las magnitudes variables se almacenarán en registros de medida. Esta decisión
evita añadir columnas opcionales por cada nueva modalidad y permite que la
configuración sea real.

No se reutilizarán `fitjourney.metric` ni `fitjourney.metric.type` para datos de
sesión. Esos modelos pertenecen al histórico corporal y de bienestar del
perfil; las medidas de actividad tienen ciclo de vida, contexto y reglas
distintas.

### 7.3. Unidades canónicas iniciales

Las unidades internas iniciales serán:

- Segundos para duración.
- Kilómetros para distancia.
- Kilogramos para peso o carga.
- Repeticiones como valor entero.
- Segundos por kilómetro para ritmo.

La presentación podrá formatear estos valores sin modificar la unidad canónica
almacenada. Las conversiones a sistemas alternativos quedan fuera del alcance
inicial.

### 7.4. Integridad histórica

Las actividades completadas conservarán la configuración efectiva con la que
fueron registradas. Archivar o modificar un catálogo no deberá reinterpretar ni
eliminar silenciosamente valores históricos.

### 7.5. Seguridad por perfil

La propiedad de todos los datos personales se resolverá a través de la
actividad y su `profile_id`. Los modelos hijos deberán permitir aplicar y probar
el mismo aislamiento, incluso cuando expongan campos relacionados almacenados
para informes.

Los catálogos serán datos globales de configuración; las sesiones, ejercicios
realizados, series y valores serán datos personales.

## 8. Documentación de modelos

### 8.1. `fitjourney.activity.type`

Catálogo de modalidades de actividad. Define su identidad, si admite ejercicios
y qué medidas deben generarse en sus sesiones. Es configuración global y no
contiene datos personales.

### 8.2. `fitjourney.activity.measure.type`

Catálogo de magnitudes utilizables en actividades y ejercicios. Establece un
código técnico estable, tipo de dato, unidad y, cuando corresponda, un cálculo
controlado. No almacena valores realizados por usuarios.

### 8.3. `fitjourney.activity.type.measure`

Modelo de configuración intermedio entre un tipo de actividad y una definición
de medida. Añade obligatoriedad, modo de introducción y orden, propiedades que
dependen del contexto del tipo y no de la definición global.

### 8.4. `fitjourney.activity`

Representa una sesión concreta y constituye la raíz de propiedad de sus datos.
Está vinculada obligatoriamente a un perfil y agrupa sus medidas, ejercicios,
procedencia y estado.

### 8.5. `fitjourney.activity.measure`

Valor manual o calculado de una definición de medida dentro de una actividad.
Su unicidad se determina por la actividad y la definición. Los valores
calculados dependen de otras líneas de la misma sesión mediante códigos
técnicos estables.

### 8.6. `fitjourney.exercise`

Catálogo global de ejercicios. Describe el movimiento y configura qué medidas
se registran en sus series. Un mismo ejercicio puede reutilizarse en múltiples
sesiones y perfiles.

### 8.7. Configuración de medidas de ejercicio

Modelo intermedio pendiente de nombre técnico definitivo que asocia ejercicios
con definiciones de medida y establece orden, obligatoriedad y modo de cálculo.
Su nombre se aprobará antes de implementar los modelos.

### 8.8. `fitjourney.activity.exercise`

Representa un ejercicio concreto realizado dentro de una sesión. Conserva su
orden, notas y series y evita utilizar una relación Many2many que no podría
alojar adecuadamente esos datos.

### 8.9. `fitjourney.activity.set`

Representa una serie de un ejercicio realizado. Agrupa las medidas que deben
interpretarse conjuntamente, como peso y repeticiones.

### 8.10. `fitjourney.activity.set.measure`

Almacena el valor manual o calculado de una definición de medida dentro de una
serie. Su propiedad y privacidad derivan de la actividad a través del ejercicio
realizado.

## 9. Escenarios de aceptación

### EA-001 — Registro de una carrera

1. El usuario crea una actividad de tipo Carrera.
2. El sistema genera duración, distancia, ritmo y frecuencia cardiaca según la
   configuración vigente.
3. El usuario introduce 2.880 segundos y 10 kilómetros.
4. El sistema calcula 288 segundos por kilómetro y muestra `04:48 min/km`.
5. El usuario completa la actividad.

Resultado esperado: la actividad queda asociada a su perfil, conserva sus
valores y el ritmo no puede editarse manualmente.

### EA-002 — Medidas obligatorias

1. El usuario crea una carrera.
2. Introduce la duración, pero deja vacía la distancia.
3. Intenta completar la actividad.

Resultado esperado: el sistema mantiene la actividad en borrador e informa de
la medida obligatoria pendiente.

### EA-003 — Sesión de gimnasio

1. El usuario crea una actividad cuyo tipo permite ejercicios.
2. Añade Press de banca.
3. Añade una serie con 60 kg y 10 repeticiones.
4. Añade una segunda serie con 65 kg y 8 repeticiones.
5. Completa la actividad.

Resultado esperado: las series permanecen vinculadas al ejercicio realizado y
a la actividad del perfil, y pueden recuperarse cronológicamente.

### EA-004 — Cambio seguro de tipo

1. El usuario crea una carrera e introduce una distancia.
2. Intenta cambiar su tipo a Ciclismo.

Resultado esperado: el sistema impide eliminar o reinterpretar silenciosamente
la medida existente y solicita una acción explícita antes del cambio.

### EA-005 — Aislamiento entre usuarios

1. Dos usuarios disponen de perfiles y actividades diferentes.
2. El primer usuario intenta consultar la actividad o las series del segundo.

Resultado esperado: las reglas de acceso impiden la consulta en todos los
modelos personales implicados.

### EA-006 — Creación fuera del formulario

1. Se crea una actividad mediante ORM o importación indicando un tipo.
2. No se proporcionan explícitamente las líneas configuradas.

Resultado esperado: el sistema crea las mismas líneas de medida que habría
preparado el formulario y no genera duplicados.

## 10. Matriz de trazabilidad

| Requisito | Estado funcional | Implementación | Verificación |
|---|---|---|---|
| ACT-RF-001 | Aprobado | Pendiente | Pendiente |
| ACT-RF-002 | Aprobado | Pendiente | Pendiente |
| ACT-RF-003 | Aprobado | Pendiente | Pendiente |
| ACT-RF-004 | Aprobado | Pendiente | Pendiente |
| ACT-RF-005 | Aprobado | Pendiente | Pendiente |
| ACT-RF-006 | Aprobado | Pendiente | Pendiente |
| ACT-RF-007 | Aprobado | Pendiente | Pendiente |
| ACT-RF-008 | Aprobado | Pendiente | Pendiente |
| ACT-RF-009 | Aprobado | Pendiente | Pendiente |
| ACT-RF-010 | Aprobado | Pendiente | Pendiente |
| ACT-RF-011 | Aprobado | Pendiente | Pendiente |
| ACT-RF-012 | Aprobado | Pendiente | Pendiente |
| ACT-RF-013 | Aprobado | Pendiente | Pendiente |
| ACT-RF-014 | Aprobado | Pendiente | Pendiente |

## 11. Decisiones pendientes antes de implementar modelos

- Nombre técnico definitivo del modelo de configuración de medidas por
  ejercicio.
- Tipos de dato exactos admitidos por las definiciones de medida en la primera
  versión.
- Representación ORM final de valor introducido, calculado y efectivo.
- Fórmula concreta y límites de uso de la repetición máxima estimada.
- Estrategia de conservación de etiquetas y unidades históricas cuando cambie
  una definición global.
- Conjunto exacto de datos iniciales que instalará el módulo.
