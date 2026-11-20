# Instrucciones de trabajo del proyecto

Estas instrucciones se aplican a todo el repositorio `odoo-docker`.

## Perfil del proyecto

- El proyecto desarrolla **FitJourney** sobre Odoo 19 Community.
- El usuario tiene experiencia avanzada con Odoo. Las explicaciones deben
  centrarse en decisiones, alternativas, riesgos y camino de implementación;
  no deben explicar conceptos básicos del framework salvo que se solicite.
- El addon principal es `addons/fitjourney_core` y los addons futuros deben usar
  el prefijo técnico `fitjourney_`.

## Límites de actuación

- No acceder, consultar ni ejecutar el entorno Docker salvo que el usuario lo
  indique expresamente en la conversación actual.
- Esto incluye, entre otros, `docker`, `docker compose`, el socket de Docker y
  la ejecución de comandos dentro de contenedores.
- No modificar `compose.yaml`, `docker/`, `config/`, `secrets/` ni otros archivos
  de infraestructura salvo petición expresa del usuario.
- Crear o modificar código funcional exclusivamente dentro de `addons/`.
- `AGENTS.md` es la única excepción permanente a la restricción anterior, ya
  que contiene las instrucciones de trabajo del repositorio.
- No leer ni mostrar archivos de `secrets/`.

## Forma de trabajo

- Seguir desarrollo dirigido por especificaciones.
- Antes de implementar una funcionalidad, definir o actualizar sus requisitos y
  criterios de aceptación en el `SPEC.md` del addon correspondiente.
- Mantener trazabilidad entre requisitos, implementación y pruebas.
- Distinguir claramente los estados `Propuesto`, `Aprobado`, `En desarrollo`,
  `Implementado` y `Verificado`.
- No marcar un requisito como `Verificado` sin haber ejecutado correctamente sus
  pruebas en un entorno Odoo compatible.
- Mantener los documentos Markdown claros y reutilizables como documentación
  técnica y funcional del TFM.
- Registrar en la especificación las decisiones de arquitectura que afecten al
  modelo de dominio, seguridad, privacidad o límites entre addons.

## Flujo de aprobación

- No crear, modificar ni eliminar archivos sin aprobación explícita previa del
  usuario.
- Trabajar en incrementos pequeños y presentar un solo cambio cada vez.
- Antes de escribir código, mostrar:
  - el objetivo del cambio;
  - los archivos afectados;
  - el contenido o diff propuesto;
  - las decisiones y consecuencias relevantes.
- Una pregunta, comentario o revisión del usuario no constituye aprobación.
- La aprobación se aplica únicamente al cambio mostrado.
- Después de aplicar un cambio aprobado, comunicar el resultado y detenerse
  antes de preparar el siguiente incremento.
- No generar conjuntamente modelos, seguridad, vistas y pruebas. Cada bloque
  deberá revisarse y aprobarse por separado.

## Criterios técnicos

- Desarrollar para Odoo 19 Community y evitar dependencias de Enterprise.
- Utilizar las APIs y convenciones propias de Odoo 19.
- Omitir `string=` en los campos cuando Odoo pueda deducir una etiqueta adecuada
  a partir del nombre técnico.
- En campos relacionales, indicar el modelo relacionado como primer argumento
  posicional; no utilizar `comodel_name=`.
- Mantener `res.users` limitado a identidad, autenticación y autorización.
- Almacenar la información funcional de FitJourney en modelos propios enlazados
  con el usuario.
- Separar en modelos históricos las magnitudes variables en el tiempo.
- Aplicar privacidad por defecto y probar ACL, record rules y aislamiento entre
  usuarios para todos los modelos con datos personales.
- El grupo Manager no debe obtener acceso transversal a datos personales salvo
  que una especificación posterior defina un mecanismo explícito y auditable.
- Mantener separados del núcleo los dominios de entrenamiento, nutrición,
  progreso avanzado, portal e inteligencia artificial.
- Evitar acoplar el núcleo a un proveedor concreto de IA.

## Validación permitida

- Se permiten comprobaciones estáticas locales que no utilicen Docker: sintaxis
  Python, XML, CSV, formato, estructura y revisión del diff.
- Si una comprobación necesita Odoo en ejecución o Docker, dejarla indicada como
  pendiente sin solicitar acceso ni ejecutarla, salvo instrucción expresa del
  usuario.
- Informar con precisión de qué se ha validado y qué permanece pendiente.

## Comunicación

- Responder preferentemente en español.
- Ser conciso y asumir conocimiento avanzado de Odoo.
- Explicar el camino y las decisiones relevantes sin convertir la respuesta en
  un tutorial general del framework.
