# FitJourney

## Descripción general

FitJourney es una aplicación de seguimiento de la actividad física y del
progreso personal, desarrollada como Trabajo de Fin de Máster (TFM) sobre
Odoo 19 Community. Reúne en un mismo lugar el historial de mediciones
corporales, el registro de sesiones de entrenamiento y las gráficas de
evolución.

El MVP se organiza en módulos especializados que se instalan desde una única
aplicación. Al abrir FitJourney, **Mi progreso** muestra la evolución del
usuario. El menú da acceso a su perfil, sus mediciones y sus actividades.

## Stack tecnológico utilizado

- **Odoo 19 Community y Python** para los modelos, la lógica de negocio y las
  reglas de acceso mediante el ORM de Odoo.
- **XML, CSV y gettext** para las vistas, los datos iniciales, los permisos y
  las traducciones al español.
- **JavaScript, Owl, QWeb y Chart.js** para el panel interactivo de progreso.
- **PostgreSQL 15** para el almacenamiento de datos.
- **Docker Engine y Docker Compose** para ejecutar los servicios en un
  entorno reproducible.
- **Traefik 3.6 y Cloudflare Tunnel** para publicar Odoo mediante HTTPS.

### Arquitectura de despliegue

```text
Navegador → Cloudflare → cloudflared → Traefik → Odoo → PostgreSQL
              HTTPS        túnel       :80       :8069    :5432
```

`cloudflared` establece una conexión saliente con Cloudflare. Traefik
redirige las peticiones del dominio hacia Odoo, y PostgreSQL se comunica
con Odoo por la red interna de Docker. El acceso público se realiza a través
del túnel y los puertos de Odoo y PostgreSQL quedan en la red interna. Este
despliegue funciona sin una IP pública fija y sin abrir puertos en el router.
El dashboard de Traefik está deshabilitado y su configuración se carga desde
un archivo.

## Instalación y ejecución

### Requisitos

- Linux con Docker Engine, Docker Compose y OpenSSL.
- Una copia del repositorio. Ejecuta los comandos desde la carpeta que contiene
  [compose.yaml](compose.yaml).
- Un dominio administrado en Cloudflare y un túnel con un hostname público.

### 1. Configurar el acceso

El repositorio utiliza `odoo.homelabsc.com`. En el túnel de Cloudflare,
configura ese hostname con el servicio de destino `http://traefik:80`.
Para desplegar en un dominio propio, usa el mismo hostname en Cloudflare y en
la regla `Host(...)` de [config/traefik-dynamic.yml](config/traefik-dynamic.yml).

### 2. Preparar los secretos locales

En una instalación nueva, crea los archivos de contraseña que utiliza Compose.
Conserva los archivos existentes cuando actualices el despliegue.

```bash
mkdir -p secrets
openssl rand -hex 32 > secrets/postgresql_password
openssl rand -hex 32 > secrets/odoo_master_password
```

Introduce el token obtenido en Cloudflare sin guardarlo en el historial del
shell.

```bash
IFS= read -r -s -p "Token de Cloudflare: " CLOUDFLARE_TUNNEL_TOKEN
printf '\n'
printf '%s\n' "$CLOUDFLARE_TUNNEL_TOKEN" > secrets/cloudflare_tunnel_token
unset CLOUDFLARE_TUNNEL_TOKEN
```

Ajusta los permisos para los usuarios internos de los contenedores.

```bash
sudo chgrp 101 secrets/postgresql_password secrets/odoo_master_password
chmod 640 secrets/postgresql_password secrets/odoo_master_password

sudo chgrp 65532 secrets/cloudflare_tunnel_token
chmod 640 secrets/cloudflare_tunnel_token
```

Los secretos quedan fuera de Git. La contraseña maestra de Odoo permite
administrar bases de datos. La contraseña de acceso del administrador se define
por separado al crear la base.

### 3. Arrancar Odoo y crear la base

La configuración de [config/odoo.conf](config/odoo.conf) espera una base
llamada `odoo`, con `dbfilter = ^odoo$` y `list_db = False`. Si todavía no
existe, establece temporalmente `list_db = True` antes del primer arranque.

```bash
docker compose up -d --build
docker compose ps
```

Abre `https://odoo.homelabsc.com` o el hostname configurado. Si es la primera
instalación, crea la base con el nombre `odoo`. Después, restaura
`list_db = False` y recrea el servicio de Odoo.

```bash
docker compose up -d --force-recreate odoo
```

### 4. Instalar FitJourney

1. Inicia sesión como administrador. Activa el modo desarrollador y pulsa
   **Actualizar lista de aplicaciones** en **Aplicaciones**.
2. Busca e instala **FitJourney** (`fitjourney`). Odoo instalará también
   `fitjourney_core`, `fitjourney_activity` y `fitjourney_statistics`.
3. Asigna al usuario el rol de FitJourney que corresponda y abre la aplicación.
   Para usar la interfaz traducida, activa **Español** en Odoo y selecciónalo
   en las preferencias del usuario.
4. Con el rol **Responsable** o **Administrador de datos**, crea al menos un
   tipo en **FitJourney → Configuración → Tipos de actividad**. Si el tipo
   requiere ejercicios, configura también sus ejercicios compatibles.

### Operación habitual

```bash
docker compose up -d                              # Arrancar
docker compose down                               # Parar y conservar los datos
docker compose restart odoo                       # Reiniciar Odoo
docker compose logs --tail=100 odoo traefik cloudflared
docker compose logs -f odoo traefik cloudflared
```

Los volúmenes `postgres_data` y `odoo_data` conservan la base de datos y el
filestore al recrear los contenedores. `docker compose down -v` elimina ambos
volúmenes y sus datos.

La carpeta `addons/` se monta en `/mnt/extra-addons` en modo de solo lectura.
Al desplegar cambios en Python, reinicia Odoo. Si cambian las vistas, los datos
o las traducciones de un módulo, actualízalo desde **Aplicaciones**.

## Estructuración y funcionalidades

### Estructura del repositorio

```text
.
├── addons/
│   ├── fitjourney/                   # Aplicación e instalación del conjunto
│   ├── fitjourney_core/              # Perfiles, mediciones y seguridad
│   ├── fitjourney_activity/          # Actividades, tipos y ejercicios
│   └── fitjourney_statistics/        # Panel Mi progreso
├── config/
│   ├── odoo.conf                     # Configuración de Odoo
│   └── traefik-dynamic.yml           # Enrutamiento del dominio
├── docker/
│   ├── odoo.Dockerfile               # Imagen personalizada de Odoo
│   └── odoo-secure-entrypoint.sh      # Arranque con secretos locales
├── secrets/                          # Directorio local excluido de Git
└── compose.yaml                      # Servicios, redes y volúmenes
```

### Funcionalidades del MVP

| Módulo | Funcionalidad | Documentación |
|---|---|---|
| `fitjourney` | Instala el conjunto de módulos y presenta FitJourney como una sola aplicación. | [Especificación](addons/fitjourney/SPEC.md) |
| `fitjourney_core` | Perfil vinculado al usuario, registro e histórico de mediciones, último valor por métrica, IMC y relación cintura-estatura. Incluye peso, estatura, composición corporal, frecuencia cardiaca en reposo y perímetro de cintura. | [Especificación](addons/fitjourney_core/SPEC.md) |
| `fitjourney_activity` | Registro manual de actividades con tipos configurables y ejercicios compatibles. Admite series, repeticiones, carga, duración, distancia, desnivel y frecuencia cardiaca según el tipo. Calcula volumen, ritmo y velocidad. | [Especificación](addons/fitjourney_activity/SPEC.md) |
| `fitjourney_statistics` | Panel inicial con cuatro gráficas personales de carga máxima por ejercicio y sesión, peso corporal, grasa corporal y frecuencia cardiaca en reposo. Incluye filtros de ejercicio y periodos de 30 días, 90 días y 12 meses. | [Especificación](addons/fitjourney_statistics/SPEC.md) |

El rol **Usuario** registra y consulta sus propios datos. El **Responsable**
administra los catálogos de métricas, tipos de actividad y ejercicios. El acceso
transversal a datos personales se concede mediante el rol **Administrador de
datos**. El panel **Mi progreso** muestra el historial propio de la cuenta
conectada.

## Próximos pasos

FitJourney podría ampliarse en tres áreas después del MVP.

- **Asistente de IA para alimentación y ejercicio.** Usar las preferencias,
  los objetivos y los registros que el usuario decida compartir para sugerir
  ideas de comidas y rutinas de entrenamiento. El usuario podría revisar,
  adaptar o descartar las propuestas.
- **Sincronización con dispositivos mediante API.** Importar sesiones,
  distancias y frecuencia cardiaca desde relojes deportivos o pulseras de
  actividad, y mediciones de peso desde básculas conectadas.
- **Integraciones con aplicaciones de terceros.** Conectar mediante API con
  servicios de entrenamiento o nutrición para incorporar el historial que el
  usuario ya tiene registrado en otras aplicaciones.

Estas integraciones podrían distribuirse como módulos opcionales. La conexión
se autorizaría por usuario y cada importación conservaría la procedencia de
los datos para poder identificar y evitar duplicados.
