# AeroConecta Chile — Aeropuerto y reserva de vuelos

Bictácora de la unidad 3 y la unidad 4

## Fecha idea: 22-10-2026

## Ficha de registro

| Campo | Detalle |
| --- | --- |
| Nombre de la Organización | AeroConecta Chile |
| Modelo de Negocio | Aeropuerto, gestión y reserva de vuelos |
| Integrantes del Equipo | Joaquín Rodríguez — *21675169-8*|
| Entidad de Contexto (ORM) | `Aerolinea` |
| Entidad Principal Gestionable (ORM) | `Vuelo` |
| Propósito de la Sesión (`request.session`) | Carpeta de reserva de vuelos con cálculo de tasa de embarque e IVA y control de cupos |

## fecha de inicio: 27-10-26 

## Funcionalidades

- **Catálogo público**: tarjetas Bootstrap, búsqueda multicampo con `Q` (código, origen, destino, descripción), filtros por aerolínea y estado, ordenamiento y paginación (6 por página). Detalle por slug (`/vuelo/LA800/`).
- **Carpeta de reserva (sesión)**: agregar vuelos validando cupos, cambiar pasajeros, quitar vuelos, vaciar, desglose (subtotal + tasa de embarque + IVA 19 % = total) y contador global en el navbar mediante un *context processor*. Al confirmar se genera un comprobante simulado y se vacía la sesión.
- **Backoffice** (`/gestion/`, solo `is_staff`): crear, editar y dar de baja (con pantalla de confirmación) / reactivar vuelos. Además, Django Admin personalizado.
- **Usuarios**: registro (con RUT validado y teléfono), login, logout (POST) y perfil con rol institucional.

## Básico git

```bash
# 1. Clonar
git clone https://github.com/Joaquin2590/aeropuerto-web.git
cd aeropuerto-web
git add .
git commit -m "proyector terminado"
git push origin main

# 2. Entorno virtual
python -m venv .venv
.venv\Scripts\activate          

# 3. Dependencias
pip install -r requirements.txt

# 4. Variables de entorno
copy .env.example .env       
# Edita .env y define SECRET_KEY

# 5. Base de datos y datos de prueba
python manage.py migrate
python manage.py poblar_datos

# 6. Ejecutar
python manage.py runserver
```

Abrir <http://127.0.0.1:8000/> · Admin: <http://127.0.0.1:8000/admin/>

## Credenciales de prueba (creadas por `poblar_datos`)

| Usuario | Contraseña | Rol |
| --- | --- | --- |
| `admin` | `Admin12345!` | Administrador / personal (`is_staff`) |
| `usuario` | `Usuario12345!` | Pasajero estándar |

## Tests

```bash
python manage.py test
```

# fecha 04-11-2026

## Bitácora de prompts (uso de IA)

> **Importante:** edita esta sección con tus prompts y tus adaptaciones reales. El docente puede preguntar por ellos en la defensa.

### Caso 1 — Arquitectura y modelado ORM
- **Prompt:** "Tengo un proyecto Django de aeropuerto con `Aerolinea` (contexto) y `Vuelo` (principal). Necesito ForeignKey con PROTECT, slug único, `MinValueValidator`, `choices` de estado, ImageField y baja lógica."
- **Respuesta técnica:** `Vuelo.aerolinea` con `on_delete=PROTECT`, `codigo_vuelo` como `SlugField(unique=True)`, `TextChoices` para el estado y campo booleano `activo`.
- **Adaptación aplicada:** el estado quedó con códigos de 3 letras (PRG/EMB/RET/CAN); agregué `ordering` por fecha de salida y la propiedad `reservable`.

### Caso 2 — Optimización de consultas
- **Prompt:** "¿Cómo evito consultas N+1 al listar vuelos con el nombre de su aerolínea en el catálogo y en la carpeta de sesión?"
- **Respuesta técnica:** usar `select_related("aerolinea")` y filtrar con `codigo_vuelo__in` en una sola consulta.
- **Adaptación aplicada:** lo apliqué en `catalogo/views.py`, `reservas/services.py` y `VueloAdmin` (`list_select_related`).

### Caso 3 — Seguridad y sesiones
- **Prompt:** "¿Cómo protejo las rutas de gestión para que solo entre el personal y cómo guardo una carpeta de reserva en `request.session` sin confiar en lo que envía el cliente?"
- **Respuesta técnica:** `@login_required` + `@user_passes_test(is_staff)`, formularios POST con `{% csrf_token %}`, y revalidar cupos/estado contra la BD en cada operación.
- **Adaptación aplicada:** decorador `staff_required` que redirige a una página 403 propia; la sesión guarda solo `{código: pasajeros}` y los precios se recalculan siempre desde la BD.

## API REST (Django REST Framework + JWT)

| Método | Ruta | Permiso requerido |
| --- | --- | --- |
| POST | `/api/auth/token/` | Público (usuario y contraseña → `access` y `refresh`) |
| POST | `/api/auth/token/refresh/` | Público (refresh → nuevo `access`) |
| GET | `/api/vuelos/` · `/api/vuelos/<id>/` | Token válido |
| POST | `/api/vuelos/` | `catalogo.add_vuelo` |
| PUT/PATCH | `/api/vuelos/<id>/` | `catalogo.change_vuelo` |
| DELETE | `/api/vuelos/<id>/` | `catalogo.delete_vuelo` |
| GET/POST/PUT/PATCH/DELETE | `/api/aerolineas/` | Igual que vuelos, con permisos de `aerolinea` |

Sin token la API responde **401**. Un usuario sin permiso (grupo *Pasajeros*) recibe **403** al intentar crear o eliminar.

Front End de demostración: <http://127.0.0.1:8000/api/demo/>

Ejemplo de token con curl:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"usuario","password":"Usuario12345!"}'
```

Luego: `curl -H "Authorization: Bearer <access>" http://127.0.0.1:8000/api/vuelos/`

## Base de datos en alwaysdata

Ver los pasos en `.env.example`. Define `DB_ENGINE=mysql` y las variables `DB_*` en tu `.env` local (nunca subas el `.env` a GitHub), luego ejecuta `python manage.py migrate` y `python manage.py poblar_datos`.


# Bitácora de trabajo Unidad 4

**Unidad 4: API REST con Django REST Framework y JWT**

| Dato | Detalle |
|---|---|
| Alumno | Joaquín Alejandro Rodríguez Navarrete |
| Asignatura | Programación Back End |
| Evaluación | Evaluación Sumativa N° 04 |
| Proyecto | AeroConecta Chile (aeropuerto-web) |
| Repositorio | github.com/Joaquin2590/aeropuerto-web (Pull Request #1) |
| Período | 1 y 2 de diciembre de 2026 |

## fecha 01-12-2026

| N° | Actividad | Resultado / observación |
|---|---|---|
| 1 | Revisión del proyecto existente y de la rúbrica de la evaluación. | Se identificó lo que faltaba: DRF, JWT, API CRUD, grupos y Front End. |
| 2 | Creación de la cuenta en alwaysdata y de la base MySQL. | Base aeroconecta64_2026 creada, con usuario aeroconecta64. |
| 3 | Configuración del archivo .env y de settings.py para leer la base de datos. | Pendiente de validar la conexión. |
| 4 | Instalación de dependencias (requirements.txt). | Se agregaron djangorestframework, djangorestframework-simplejwt y PyMySQL. |
| 5 | Resolución de errores de arranque: falta SECRET_KEY y mysqlclient 2.2.1 o superior. | Se creó .env y se ajustó pymysql.version_info. |
| 6 | Creación de la app api: serializers, views, urls y tests. | Código escrito y revisado. |
| 7 | Configuración de grupos de permisos en poblar_datos y bienvenida del admin. | Grupos Pasajeros y Operadores; admin con bienvenida personalizada. |

## fecha 02-12-2026

| N° | Actividad | Resultado / observación |
|---|---|---|
| 1 | Diagnóstico del error Access denied al conectar con alwaysdata. | Se cambió la contraseña del usuario aeroconecta64 y se actualizó .env. |
| 2 | Ejecución de migrate, poblar_datos y revisión del superusuario. | Tablas creadas; datos cargados; superusuario admin disponible. |
| 3 | Resolución de incompatibilidad entre DRF y Django 6.1 (cc_delim_re). | Se actualizó djangorestframework; check sin problemas. |
| 4 | Ejecución de los tests de la API con base SQLite local. | 4 tests, OK. |
| 5 | Prueba del Front End en /api/demo/. | Usuario sin permiso: 403. Admin: POST 201 y DELETE 204. |
