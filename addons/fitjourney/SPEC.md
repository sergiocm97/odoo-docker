# FitJourney — Especificación del módulo de aplicación

| Campo | Valor |
|---|---|
| Módulo técnico | `fitjourney` |
| Nombre de producto | FitJourney |
| Versión objetivo | Odoo 19 Community |
| Versión de la especificación | 0.1.1 |
| Estado | Aprobado |

## 1. Propósito

`fitjourney` es el punto de instalación principal de FitJourney.

Su responsabilidad es agrupar los módulos que componen la aplicación y
presentar el producto como una única aplicación dentro de Odoo. No contiene
modelos de negocio ni lógica funcional propia.

## 2. Dependencias

La instalación de `fitjourney` instalará automáticamente todos los módulos
obligatorios de la aplicación.

Dependencias actuales:

- `fitjourney_core`: perfiles, seguridad y elementos funcionales compartidos.
- `fitjourney_statistics`: panel Mi progreso y entrada principal de FitJourney.
  Este addon incorpora `fitjourney_activity` como dependencia para leer el
  historial de entrenamiento.

Los módulos opcionales, especialmente integraciones externas y funcionalidades
de inteligencia artificial, no se añadirán como dependencias obligatorias sin
una decisión explícita.

## 3. Responsabilidades

El módulo deberá:

- Ser la única aplicación principal de FitJourney visible en el catálogo de
  aplicaciones de Odoo.
- Proporcionar el nombre comercial y la presentación general del producto.
- Declarar las dependencias funcionales necesarias para una instalación
  estándar.
- Mantenerse libre de modelos y lógica de negocio.

## 4. Política de modularidad

Los modelos, vistas, permisos y reglas de negocio pertenecerán a sus respectivos
módulos funcionales.

`fitjourney` actuará exclusivamente como módulo agregador. Los módulos
funcionales dependerán de `fitjourney_core`, nunca de este agregador.
