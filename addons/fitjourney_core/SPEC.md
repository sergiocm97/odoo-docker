# FitJourney Core — Especificación funcional

| Campo | Valor |
|---|---|
| Módulo técnico | `fitjourney_core` |
| Nombre de producto | FitJourney |
| Versión objetivo | Odoo 19 Community |
| Versión de la especificación | 0.10.3 |
| Estado | Borrador inicial |

## Cómo leer este documento

Este archivo es la fuente de verdad del comportamiento esperado de
`fitjourney_core`. Describe tanto decisiones aprobadas como trabajo todavía no
implementado; por ello, una característica no debe presentarse como disponible
solo porque aparezca en esta especificación.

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
una decisión todavía abierta. La matriz de trazabilidad muestra el estado real
de cada requisito y deberá actualizarse en el mismo cambio que su código.

## 1. Propósito

FitJourney es una aplicación personal de fitness y bienestar. Su finalidad es
ayudar a cada usuario a conocer su situación actual, definir objetivos y seguir
su evolución mediante información comprensible y trazable.

`fitjourney_core` será el núcleo funcional y técnico de la aplicación. Definirá
el perfil del usuario, sus preferencias, objetivos y métricas de progreso, así
como las reglas de seguridad que deberán respetar los módulos posteriores.

El perfil se implementará como un modelo independiente relacionado uno a uno
con `res.users`. El modelo de usuario conservará exclusivamente sus
responsabilidades de identidad, autenticación y autorización.

El producto se orienta al bienestar y al acondicionamiento físico. No pretende
diagnosticar enfermedades, sustituir a profesionales sanitarios ni almacenar
una historia clínica.

## 2. Principios de producto

1. **Propiedad del dato:** cada usuario controla sus datos personales.
2. **Privacidad por defecto:** un usuario no puede consultar información de
   otros usuarios.
3. **Progreso comprensible:** las métricas deben mostrar tendencias y contexto,
   no limitarse a guardar números.
4. **Modularidad:** entrenamiento, nutrición e inteligencia artificial se
   desarrollarán como addons independientes.
5. **IA supervisada:** una recomendación generada por IA será una sugerencia y
   nunca una decisión médica automática.
6. **Trazabilidad:** los datos introducidos y las recomendaciones deben conservar
   su fecha y procedencia.

## 2.1. Glosario

| Término | Definición en FitJourney |
|---|---|
| Perfil | Identidad funcional que vincula un usuario de Odoo con sus datos de FitJourney |
| Objetivo | Resultado personal que el usuario quiere alcanzar y seguir en el tiempo |
| Tipo de métrica | Definición de qué se mide y qué unidades son válidas |
| Medición | Valor concreto de una métrica registrado en una fecha |
| Datos de bienestar | Información personal sobre actividad y condición física que no constituye una historia clínica |
| Recomendación | Sugerencia informativa que el usuario puede aceptar o ignorar |

## 3. Actores

### Usuario de FitJourney

- Gestiona exclusivamente su propio perfil.
- Define y actualiza sus objetivos.
- Registra y consulta sus métricas.
- Decide qué datos opcionales quiere proporcionar.
- Puede solicitar la exportación o eliminación de sus datos.

### Responsable de FitJourney

- Configura catálogos y parámetros globales.
- Gestiona incidencias funcionales.
- No accede por defecto a datos personales de bienestar.
- Solo podrá acceder a ellos mediante un permiso explícito y auditable.

### Administrador de datos de FitJourney

- Administra el catálogo y conserva las capacidades del responsable.
- Puede consultar y gestionar transversalmente perfiles y mediciones.
- Recibe este acceso mediante el grupo explícito
  `fitjourney_core.group_fitjourney_data_administrator`.
- Su asignación debe limitarse a usuarios autorizados y no deriva
  automáticamente de la administración técnica de Odoo.

### Administrador técnico de Odoo

- Instala y mantiene los módulos.
- Administra usuarios, grupos y configuración técnica.
- Su capacidad técnica no debe utilizarse como sustituto de los permisos
  funcionales de FitJourney.

## 4. Alcance del núcleo

### Incluido en la primera versión

- Perfil personal vinculado a un usuario de Odoo.
- Preferencias de idioma y zona horaria.
- Registro del consentimiento para tratar datos de bienestar.
- Definición y seguimiento de objetivos personales.
- Registro manual de métricas y mediciones.
- Consulta cronológica de la evolución.
- Seguridad por propietario y roles.
- Archivado, exportación y eliminación de datos personales.

### Fuera del alcance de `fitjourney_core`

- Catálogo de ejercicios y creación de entrenamientos.
- Planificación nutricional o elaboración de dietas.
- Integraciones con dispositivos o aplicaciones externas.
- Generación de recomendaciones mediante IA.
- Diagnósticos, tratamientos o historiales médicos.
- Gestión de gimnasios, centros deportivos, cuotas o facturación.

Estas capacidades deberán implementarse en módulos separados que dependan de
`fitjourney_core`.

## 5. Requisitos funcionales

### RF-001 — Perfil único y automático

Cada registro de `res.users` tendrá exactamente un perfil de FitJourney.

El perfil se creará automáticamente al crear el usuario, sin requerir una
acción posterior ni la aceptación previa del consentimiento. Inicialmente solo
contendrá su propietario y los valores predeterminados; no contendrá datos de
salud o bienestar.

Al instalar el módulo se crearán los perfiles que falten para los usuarios que
ya existan en la base de datos.

El sistema impedirá crear manualmente un segundo perfil, cambiar su propietario
o eliminarlo mientras exista el usuario asociado. Al eliminar el usuario, su
perfil se eliminará mediante la relación configurada.

La fecha de nacimiento, cuando el usuario decida proporcionarla, pertenecerá al
perfil. La edad será calculada y no se almacenará como un valor independiente.
Las magnitudes variables en el tiempo, incluidas altura y peso, no serán campos
del perfil: se registrarán como mediciones.

### RF-002 — Acceso privado

El usuario solamente podrá leer, crear, modificar o eliminar registros que
pertenezcan a su perfil. Cualquier excepción deberá concederse mediante un grupo
específico y quedar documentada.

### RF-003 — Preferencias personales

El perfil utilizará el idioma y la zona horaria configurados en el usuario de
Odoo.

FitJourney no ofrecerá inicialmente una preferencia entre sistema métrico e
imperial. Cada tipo de métrica tendrá una unidad fija seleccionada entre `kg`,
`cm`, `%` y `bpm`.

### RF-004 — Consentimiento

Antes de registrar información de bienestar, el usuario deberá aceptar una
declaración de privacidad. Se guardarán la versión aceptada y la fecha del
consentimiento. La revocación impedirá añadir nueva información sensible hasta
que exista un consentimiento válido.

### RF-005 — Objetivos

El usuario podrá crear varios objetivos, pero deberá identificar cuáles están
activos. Cada objetivo podrá contener:

- Tipo: peso, fuerza, resistencia, hábito o personalizado.
- Descripción.
- Valor inicial y valor objetivo cuando sean aplicables.
- Unidad de medida.
- Fecha de inicio y fecha objetivo.
- Estado: borrador, activo, alcanzado, cancelado o archivado.

### RF-006 — Métricas

El usuario podrá registrar mediciones fechadas asociadas a su perfil.
Al pulsar «Nuevo» en el listado general de Mediciones, el formulario
cargará por defecto el perfil activo del usuario conectado.

El catálogo inicial incluirá:

| Código | Métrica | Unidad |
|---|---|---|
| `weight` | Peso corporal | kg |
| `height` | Altura | cm |
| `muscle_mass_percentage` | Porcentaje de masa muscular | % |
| `body_fat_percentage` | Porcentaje de grasa corporal | % |
| `resting_heart_rate` | Frecuencia cardiaca en reposo | bpm |
| `waist_circumference` | Circunferencia de cintura | cm |

Cada medición contendrá:

- Perfil propietario.
- Tipo de métrica.
- Fecha y hora de medición.
- Valor introducido.
- Unidad de medida determinada por el tipo de métrica.
- Procedencia.
- Nota opcional.

La procedencia inicial será `manual`. Futuras integraciones podrán añadir
dispositivos, importaciones o recomendaciones sin modificar el significado de
los registros existentes.

Las unidades se almacenarán mediante una selección local en el tipo de métrica.
El tipo determinará la unidad aplicable y el usuario no podrá seleccionarla en
cada medición.

La primera versión no realizará conversiones entre sistemas de unidades.

### RF-007 — Evolución

El usuario podrá consultar sus mediciones en orden cronológico y filtrar por
tipo y periodo. El sistema mostrará el último valor y la variación respecto al
registro anterior comparable.

### RF-008 — Calidad de datos

El sistema rechazará fechas futuras cuando no tengan sentido funcional, valores
no numéricos y unidades incompatibles con el tipo de métrica. Los límites de
validación deberán evitar errores evidentes sin emitir juicios médicos.

Para las métricas iniciales se aplicarán estas restricciones estructurales:

- Peso, altura y frecuencia cardiaca deberán ser mayores que cero.
- Los porcentajes deberán estar comprendidos entre cero y cien.
- Una medición no podrá tener una unidad incompatible con su tipo.
- No se admitirán mediciones con fecha futura.

Estas validaciones evitarán datos imposibles, pero no establecerán rangos
médicos ni emitirán diagnósticos.

### RF-009 — Ciclo de vida de los datos

Los objetivos podrán archivarse sin perder su histórico. El usuario podrá
exportar sus datos en un formato interoperable y solicitar su eliminación. La
implementación deberá distinguir entre archivado funcional y eliminación por
privacidad.

### RF-010 — Acceso directo al perfil

La opción «Mi perfil» abrirá directamente el formulario del perfil
correspondiente al usuario autenticado.

El usuario no pasará por una vista de lista ni tendrá que crear o seleccionar
su perfil manualmente.

### RF-011 — Resumen y acceso al histórico

El formulario del perfil mostrará en su parte superior un botón estadístico por
cada métrica inicial:

- Peso corporal.
- Altura.
- Porcentaje de masa muscular.
- Porcentaje de grasa corporal.
- Frecuencia cardiaca en reposo.
- Circunferencia de cintura.

Cada botón mostrará el último valor disponible en la unidad definida por el
tipo de métrica. Si no existen mediciones, indicará que todavía no hay datos.

Al seleccionar un botón, el sistema abrirá una vista de lista que contendrá
exclusivamente el histórico del perfil autenticado para ese tipo de métrica. Las
mediciones se ordenarán desde la más reciente hasta la más antigua.

Desde esa lista el usuario podrá crear una medición. El formulario de creación
recibirá automáticamente:

- El perfil del usuario.
- El tipo de métrica seleccionado.
- La fecha y hora actuales.

El usuario podrá sustituir la fecha y hora predeterminadas por un momento
anterior, pero nunca por uno futuro.

Los valores mostrados en el perfil se calcularán desde el histórico y no se
almacenarán como datos independientes.

El perfil mostrará también el índice de masa corporal como indicador derivado
del último peso en kilogramos y la última altura en centímetros:

`IMC = peso (kg) / altura² (m²)`

El valor no se almacenará ni generará una medición independiente. Si falta el
peso o la altura, permanecerá vacío. Ambos valores podrán proceder de fechas
distintas, ya que se utilizará la última medición disponible de cada tipo.

Como referencia orientativa para adultos, el helper del campo mostrará los
siguientes baremos de la Organización Mundial de la Salud:

| IMC | Clasificación |
|---:|---|
| Menor de 18,5 | Bajo peso |
| 18,5–24,9 | Peso normal |
| 25,0–29,9 | Preobesidad |
| 30,0–34,9 | Obesidad de clase I |
| 35,0–39,9 | Obesidad de clase II |
| 40,0 o superior | Obesidad de clase III |

El helper advertirá de que el IMC es un indicador de cribado, no un
diagnóstico, y de que estos baremos de adultos no deben aplicarse directamente
a menores. Referencia: [OMS, Nutrition — maintaining a healthy
lifestyle](https://www.who.int/europe/news-room/fact-sheets/item/nutrition---maintaining-a-healthy-lifestyle).

El perfil mostrará además la relación cintura-altura como indicador derivado de
la última circunferencia de cintura y la última altura, ambas expresadas en
centímetros:

`relación cintura-altura = cintura (cm) / altura (cm)`

El valor no se almacenará ni generará una medición independiente. Permanecerá
vacío si falta alguna de las dos medidas y podrá combinar valores registrados
en fechas diferentes.

El helper utilizará como referencia orientativa los baremos de NICE:

| Relación | Clasificación |
|---:|---|
| 0,40–0,49 | Adiposidad central saludable |
| 0,50–0,59 | Adiposidad central aumentada |
| 0,60 o superior | Adiposidad central elevada |

También indicará la recomendación simplificada de mantener la cintura por
debajo de la mitad de la altura y advertirá de que se trata de un indicador de
cribado, no de un diagnóstico. Para adultos, estos baremos se recomiendan
principalmente cuando el IMC es inferior a 35 kg/m². Referencia: [NICE,
Identifying and assessing overweight, obesity and central
adiposity](https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity).

### RF-012 — Administración del catálogo de métricas

Los usuarios de FitJourney tendrán acceso de solo lectura al modelo
`fitjourney.metric.type`. Este acceso permitirá resolver el nombre y la unidad
de las métricas utilizadas en sus mediciones.

Los usuarios no tendrán acceso a menús ni acciones de administración del
catálogo y no podrán crear, modificar ni eliminar tipos de métricas.

Los usuarios pertenecientes a
`fitjourney_core.group_fitjourney_manager` podrán acceder a las vistas de
configuración y tendrán permisos completos sobre el catálogo. La eliminación de
un tipo utilizado por mediciones quedará limitada por las relaciones
configuradas en los modelos.

## 6. Arquitectura y catálogo de modelos

### 6.1. Visión general del addon

`fitjourney_core` concentra la identidad funcional del usuario, el catálogo de
tipos de métricas y el historial personal de mediciones. Los dominios de
entrenamiento, nutrición, progreso avanzado e inteligencia artificial quedan
fuera de este addon.

Los datos personales se relacionan directa o indirectamente con
`fitjourney.profile`. Esta estructura permite aplicar la privacidad por
propietario sin trasladar información funcional a `res.users`. Los responsables
funcionales no obtienen acceso transversal a perfiles por pertenecer al grupo
de gestión.

| Modelo | Tipo | Responsabilidad principal | Estado |
|---|---|---|---|
| `fitjourney.profile` | Propio | Identidad funcional y resumen del usuario | Implementado |
| `fitjourney.metric.type` | Propio | Catálogo global de magnitudes y unidades | Implementado |
| `fitjourney.metric` | Propio | Histórico fechado de mediciones personales | Implementado, pendiente de seguridad y vistas |
| `res.users` | Extensión | Creación automática del perfil | Implementado |
| `fitjourney.goal` | Previsto | Seguimiento de objetivos personales | Propuesto |

### 6.2. Modelo `fitjourney.profile`

Representa la identidad funcional de FitJourney asociada de forma obligatoria
y única a un usuario de Odoo. Conserva la fecha de nacimiento opcional y las
preferencias relacionadas de idioma y zona horaria.

Características principales:

- Relación uno a uno con `res.users` mediante `user_id`.
- Eliminación en cascada cuando se elimina el usuario propietario.
- Edad calculada desde `birth_date` y no almacenada.
- Relación `metric_ids` con el histórico personal.
- Últimos valores de las seis métricas iniciales calculados desde el
  histórico, sin almacenarlos como datos independientes.
- Índice de masa corporal calculado desde el último peso y la última altura,
  con helper de interpretación y sin persistencia propia.
- Relación cintura-altura calculada desde las últimas medidas disponibles, con
  helper de interpretación y sin persistencia propia.
- Restricción SQL que impide crear más de un perfil por usuario.
- Regla funcional que impide cambiar el propietario del perfil.
- Acceso ordinario limitado al propietario y acceso transversal reservado al
  administrador de datos.
- Formulario con seis botones estadísticos que muestran el último valor y
  abren el histórico del perfil filtrado por tipo.

Implementación: `models/fitjourney_profile.py`. Requisitos relacionados:
RF-001, RF-002, RF-003, RF-010 y RF-011.

### 6.3. Modelo `fitjourney.metric.type`

Define el catálogo global de magnitudes que pueden registrarse. No contiene
datos personales y su administración corresponde al responsable de
FitJourney.

Características principales:

- Nombre traducible y código técnico único.
- Unidad fija seleccionada entre `kg`, `cm`, `%` y `bpm`.
- Regla de validación positiva o porcentual.
- Orden configurable y archivado mediante `active`.
- Relación uno a muchos con `fitjourney.metric`.
- Datos iniciales no actualizables para peso, altura, masa muscular, grasa
  corporal y frecuencia cardiaca en reposo.

Implementación: `models/fitjourney_metric_type.py`. Requisitos relacionados:
RF-006, RF-008 y RF-012.

### 6.4. Modelo `fitjourney.metric`

Almacena cada valor observado para un perfil, un tipo de métrica y un momento
concretos. Es el histórico que actúa como fuente de verdad para los resúmenes y
la evolución del usuario.

Características principales:

- Propietario indirecto obligatorio mediante `profile_id`.
- Perfil activo del usuario conectado como valor predeterminado de `profile_id`.
- Tipo obligatorio mediante `metric_type_id` y unidad relacionada de solo
  lectura.
- Fecha y hora `measured_at`, valor numérico, procedencia y nota opcional.
- Procedencia inicial `manual`, ampliable por futuras integraciones.
- Orden descendente por fecha y, en caso de empate, por identificador.
- Eliminación en cascada con el perfil y restricción al eliminar el tipo.
- Rechazo de fechas futuras, valores no positivos y porcentajes fuera del
  intervalo de cero a cien.
- Acceso ordinario limitado por el propietario indirecto del perfil y acceso
  transversal reservado al administrador de datos.
- Vistas general de lista, formulario y búsqueda, con acción y menú
  `Measurements`.
- Acciones segmentadas desde el perfil con valores predeterminados de perfil,
  tipo y fecha para nuevas mediciones.

Implementación: `models/fitjourney_metric.py`. Requisitos relacionados: RF-002,
RF-006, RF-007, RF-008 y RF-011. La ACL, la regla de propietario, las vistas y
las pruebas se desarrollarán en incrementos posteriores.

### 6.5. Extensión de `res.users`

La extensión mantiene `res.users` limitado a identidad, autenticación y
autorización. No incorpora campos personales de FitJourney; únicamente crea el
perfil ausente después de crear un usuario.

Características principales:

- Sobrescritura múltiple de `create` mediante `@api.model_create_multi`.
- Creación idempotente de perfiles a través de
  `_create_fitjourney_profiles`.
- Uso controlado de `sudo` para completar la relación estructural obligatoria.

Implementación: `models/res_users.py`. Requisito relacionado: RF-001.

## 7. Seguridad y privacidad

- Se crearán los grupos `fitjourney_core.group_fitjourney_user`,
  `fitjourney_core.group_fitjourney_manager` y
  `fitjourney_core.group_fitjourney_data_administrator`.
- `Manager` implicará `User` y `Data Administrator` implicará `Manager`.
- Las reglas de registros se basarán en el propietario del perfil, no solamente
  en ocultar menús o vistas.
- El acceso transversal a perfiles y mediciones solo se concederá mediante el
  grupo `Data Administrator`, cuyas reglas amplían explícitamente el dominio
  del propietario.
- Los campos sensibles no se incluirán innecesariamente en registros, mensajes
  o trazas técnicas.
- No se usarán datos reales de salud en demostraciones o pruebas automatizadas.
- Los módulos de IA requerirán consentimiento independiente antes de enviar
  información a servicios externos.
- La especificación de cada integración deberá enumerar exactamente qué datos
  abandona la instancia de Odoo y durante cuánto tiempo se conservan.

## 8. Requisitos no funcionales

### RNF-001 — Compatibilidad

El módulo será compatible con Odoo 19 Community y no dependerá de módulos
Enterprise.

### RNF-002 — Modularidad

`fitjourney_core` no dependerá de módulos de entrenamiento, nutrición o IA. Las
dependencias siempre apuntarán desde las extensiones hacia el núcleo.

### RNF-003 — Pruebas

Cada requisito funcional implementado tendrá al menos una prueba automatizada de
su comportamiento principal y otra para sus restricciones de seguridad cuando
proceda.

### RNF-004 — Internacionalización

Los textos visibles no se escribirán directamente en la lógica de negocio. El
idioma inicial será español, manteniendo la aplicación preparada para traducción.

### RNF-005 — Rendimiento

La consulta de la evolución de un usuario no deberá cargar mediciones de otros
usuarios ni realizar una consulta por cada registro mostrado.

### RNF-006 — Accesibilidad

La información esencial no dependerá únicamente del color. Formularios, estados
y gráficas deberán incluir etiquetas o descripciones comprensibles.

## 9. Escenarios de aceptación del MVP

### EA-001 — Creación automática del perfil

**Dado** que se crea un usuario de Odoo  
**cuando** finaliza la creación de `res.users`  
**entonces** existe exactamente un perfil vacío vinculado a ese usuario.

### EA-002 — Aislamiento entre usuarios

**Dado** que Ana y Luis tienen perfiles distintos  
**cuando** Ana consulta objetivos o mediciones  
**entonces** no puede ver, modificar ni descubrir los registros de Luis.

### EA-003 — Registro de una medición

**Dado** un perfil con consentimiento válido  
**cuando** el usuario registra una medición compatible con su tipo y unidad  
**entonces** la medición aparece en su histórico con fecha y procedencia.

Si el usuario tiene un perfil activo y pulsa «Nuevo» desde el listado general
de Mediciones, el formulario muestra su perfil y la medición se guarda
asociada a él.

### EA-004 — Seguimiento de un objetivo

**Dado** un objetivo activo y mediciones relacionadas  
**cuando** el usuario consulta su progreso  
**entonces** puede comparar el valor inicial, el último valor y el valor objetivo.

### EA-005 — Revocación del consentimiento

**Dado** un usuario que revoca su consentimiento  
**cuando** intenta registrar una nueva medición  
**entonces** el sistema rechaza la operación y explica cómo volver a habilitarla.

### EA-006 — Apertura directa de Mi perfil

**Dado** un usuario autenticado con acceso a FitJourney  
**cuando** selecciona «Mi perfil»  
**entonces** el sistema abre directamente el formulario de su propio perfil.

### EA-007 — Resumen actual del perfil

**Dado** un perfil con varias mediciones  
**cuando** el usuario abre «Mi perfil»  
**entonces** visualiza un botón por métrica con su valor más reciente en la
unidad definida por el tipo de métrica.

### EA-008 — Acceso y alta desde el histórico

**Dado** que el usuario selecciona uno de los botones de métricas  
**cuando** se abre el histórico  
**entonces** solo aparecen sus mediciones de ese tipo ordenadas desde la más
reciente.

**Dado** que el usuario crea una medición desde ese histórico  
**cuando** se abre el formulario de alta  
**entonces** el perfil, el tipo de métrica y la fecha y hora actuales aparecen
como valores predeterminados.

**Dado** que el usuario modifica la fecha de una medición  
**cuando** selecciona una fecha pasada  
**entonces** el sistema permite guardarla.

**Dado** que selecciona una fecha futura  
**cuando** intenta guardar la medición  
**entonces** el sistema rechaza la operación.

### EA-009 — Administración del catálogo de métricas

**Dado** un usuario de FitJourney  
**cuando** utiliza una métrica desde una medición  
**entonces** puede consultar su nombre y unidad.

**Dado** ese mismo usuario  
**cuando** intenta crear, modificar o eliminar un tipo de métrica  
**entonces** el sistema rechaza la operación y no muestra opciones de
administración del catálogo.

**Dado** un responsable perteneciente a  
`fitjourney_core.group_fitjourney_manager`  
**cuando** accede a la configuración de FitJourney  
**entonces** puede consultar y administrar los tipos de métricas.

## 9.1. Matriz de trazabilidad

Esta tabla distingue lo especificado de lo realmente desarrollado. Una fila
solo pasará a `Verificado` cuando existan implementación y pruebas suficientes.

| Requisito | Escenario relacionado | Estado | Implementación/prueba |
|---|---|---|---|
| RF-001 | EA-001, EA-002 | Aprobado | Automatización pendiente |
| RF-002 | EA-002 | Implementado | Reglas de propietario y administrador de datos; pruebas pendientes de ejecución |
| RF-003 | Pendiente de definir | Propuesto | Pendiente |
| RF-004 | EA-001, EA-005 | Propuesto | Pendiente |
| RF-005 | EA-004 | Propuesto | Pendiente |
| RF-006 | EA-003, EA-007 | Implementado | Catálogo, modelo, seguridad y vistas; pruebas pendientes |
| RF-007 | EA-004 | Propuesto | Pendiente |
| RF-008 | EA-003, EA-008 | Implementado | Validaciones y valores predeterminados implementados; pruebas pendientes |
| RF-009 | Pendiente de definir | Propuesto | Pendiente |
| RF-010 | EA-006 | Aprobado | Navegación directa pendiente |
| RF-011 | EA-007, EA-008 | Implementado | Últimos valores, históricos y acciones implementados; pruebas pendientes |
| RF-012 | EA-009 | Implementado | Modelo, ACL y vistas; pruebas pendientes de ejecución |

## 10. Módulos previstos

| Módulo | Finalidad |
|---|---|
| `fitjourney_training` | Ejercicios, rutinas, sesiones y planificación |
| `fitjourney_progress` | Informes, gráficas, logros y comparativas avanzadas |
| `fitjourney_nutrition` | Hábitos, alimentos y planificación nutricional |
| `fitjourney_portal` | Experiencia web personal para el usuario |
| `fitjourney_ai` | Configuración, proveedores y trazabilidad común de IA |
| `fitjourney_ai_training` | Recomendaciones y adaptación de entrenamientos |
| `fitjourney_ai_nutrition` | Sugerencias nutricionales con límites de seguridad |

## 11. Flujo de desarrollo dirigido por especificaciones

Para cada incremento:

1. Elegir uno o varios requisitos `RF-*`.
2. Resolver y documentar las decisiones pendientes que les afecten.
3. Añadir o ajustar sus escenarios de aceptación `EA-*`.
4. Diseñar modelos, permisos y vistas únicamente para cubrir esos escenarios.
5. Escribir pruebas automatizadas a partir de los escenarios.
6. Implementar el comportamiento mínimo que haga pasar las pruebas.
7. Verificar seguridad, traducciones y documentación.
8. Actualizar la versión de esta especificación y registrar el cambio.

Un requisito no se considerará terminado hasta que su criterio de aceptación sea
verificable y las reglas de acceso relevantes estén probadas.

## 12. Decisiones pendientes

- Definir si el responsable funcional puede obtener acceso temporal a un perfil
  para prestar soporte y cómo se auditaría.
- Concretar el formato de exportación de datos personales.
- Determinar qué métricas pertenecen al núcleo y cuáles deben trasladarse a
  módulos especializados.
- Definir la política de conservación tras revocar el consentimiento.
- Decidir si el portal se incluye en el MVP o en una segunda iteración.

## 13. Criterio de finalización del MVP

El MVP estará terminado cuando los escenarios `EA-001` a `EA-008` puedan
ejecutarse satisfactoriamente, existan pruebas de aislamiento entre usuarios y
el módulo pueda instalarse y desinstalarse en una base limpia de Odoo 19 sin
errores ni datos residuales inesperados.

## 14. Historial de cambios

| Versión | Cambio |
|---|---|
| 0.1.0 | Definición inicial de propósito, alcance, requisitos y escenarios |
| 0.2.0 | Convenciones de lectura, glosario y matriz de trazabilidad |
| 0.3.0 | Decisión de perfil separado e implementación inicial de RF-001 y RF-002 |
| 0.4.0 | Creación automática del perfil y acceso directo desde «Mi perfil» |
| 0.5.0 | Catálogo inicial de métricas, resumen y acceso a históricos |
| 0.6.0 | Unidades fijas por tipo de métrica mediante `uom.uom` y eliminación de la preferencia métrico/imperial |
| 0.7.0 | Acceso técnico de lectura para usuarios y administración del catálogo de métricas restringida a `base.group_system` |
| 0.7.1 | Administración del catálogo trasladada de `base.group_system` al grupo funcional `group_fitjourney_manager` |
| 0.7.2 | Reactivación diagnóstica del catálogo de tipos de métricas sin dependencia directa de `uom` |
| 0.7.3 | Separación de la navegación de FitJourney en un archivo de menús independiente |
| 0.8.0 | Sustitución de `uom.uom` por una selección local de unidades en el catálogo de métricas |
| 0.9.0 | Modelo de mediciones, últimos valores calculados y catálogo documental de modelos |
| 0.9.1 | Seguridad de mediciones y grupo Data Administrator con acceso transversal explícito |
| 0.10.0 | Catálogo inicial, vistas de mediciones y accesos segmentados desde el perfil |
| 0.10.1 | IMC calculado en el perfil con baremos orientativos para adultos y advertencias de uso |
| 0.10.2 | Circunferencia de cintura y relación cintura-altura calculada con referencia NICE |
| 0.10.3 | Perfil activo del usuario como valor predeterminado al crear una medición desde el listado general |

## 15. Aislamiento diagnóstico temporal

El addon se está reconstruyendo temporalmente por incrementos aislados para
localizar el origen del fallo de carga del cliente web.

La prueba aislada de la dependencia directa `uom`, manteniendo desactivado el
modelo `fitjourney.metric.type`, reprodujo el fallo de carga del cliente web.
Los logs de Odoo no registraron ninguna excepción y el bundle JavaScript
regenerado mantuvo el mismo identificador. Para eliminar ese acoplamiento, el
catálogo utiliza temporalmente una selección local de unidades y el modelo, sus
ACL, vistas y menús vuelven a estar activos.

Las vistas de lista y formulario de `fitjourney.profile` vuelven a estar
activas. La acción de acceso directo y los menús de FitJourney también vuelven
a estar activos como un único incremento de navegación.

La categoría, el privilegio y los grupos de FitJourney vuelven a estar activos
como incremento aislado para comprobar su compatibilidad con la jerarquía de
grupos de Odoo 19. La jerarquía incorpora `Data Administrator` como rol
superior a `Manager` para conceder acceso transversal de forma explícita.

La ACL de `fitjourney.profile` y la regla de propietario vuelven a estar
activas como incrementos aislados. El acceso concedido a los miembros de
`group_fitjourney_user` queda limitado a los perfiles cuyo `user_id` coincide
con el usuario autenticado. `fitjourney.metric` aplica el mismo aislamiento a
través de `profile_id.user_id`; las reglas adicionales de `Data Administrator`
permiten acceder a todos los perfiles y mediciones.

La creación automática de perfiles para nuevos registros de `res.users` vuelve
a estar activa como incremento aislado. La creación retroactiva de perfiles
para los usuarios existentes continúa pendiente.

Los menús de perfil y configuración se cargan desde
`views/fitjourney_menus.xml`, después de las acciones a las que hacen
referencia.

Esta configuración no constituye una versión funcional ni modifica el estado de
verificación de los requisitos. En particular, RF-001 permanece parcialmente
implementado y RF-002, RF-010 y RF-012 permanecen sin verificar mientras dure
el aislamiento.
