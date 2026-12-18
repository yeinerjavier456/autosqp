# AutosQP - Sistema de Gestión para Concesionarios

AutosQP es una plataforma integral SaaS para la gestión de concesionarios de vehículos. Permite administrar inventarios, gestión de leads (Facebook, TikTok, WhatsApp, etc.), roles de usuarios y configuración multi-empresa.

## 🚀 Características Principales

*   **Gestión de Inventario**: CRUD completo de vehículos con carga de fotos y selección inteligente de Marcas/Modelos.
*   **Gestión de Leads**: Centralización de prospectos desde múltiples fuentes.
*   **Multi-Tenancy**: Soporte para múltiples empresas con configuraciones independientes.
*   **Roles y Permisos**: Sistema robusto con roles de Super Admin, Admin de Empresa, Asesor y Usuario.
*   **Analítica**: Dashboard con gráficas y estadísticas de rendimiento.
*   **Diseño Moderno**: Interfaz React con TailwindCSS.

## Fecha de ingreso y supervisión de leads antiguos

Los administradores pueden definir la fecha de ingreso al crear un lead o en
«Datos del lead → Guardar datos». Se muestra y se ingresa en horario de Bogotá;
la base de datos conserva UTC. La antigüedad de las tarjetas usa esa fecha y
conserva las prioridades visuales existentes de crédito y compra.

La plantilla Excel incluye «Fecha de ingreso». Un archivo exportado también
puede actualizar su columna «Fecha de creación». Se admiten fechas de Excel,
DD/MM/AAAA HH:MM e ISO; vacío conserva la fecha al actualizar y usa la actual al
crear. Las fechas inválidas/futuras generan error de fila. Actualizar datos sin
cambiar estado no reinicia el tiempo del estado ni altera las fechas del historial.

Al sincronizar un equipo, los supervisores inactivos se reemplazan por activos
de la misma empresa: primero del mismo rol, después con supervisión habilitada,
y finalmente administradores. Se conservan los supervisores activos existentes,
sin duplicados ni asignar al responsable como su propio supervisor. Si no existe
reemplazo elegible, se retira el vínculo inactivo sin bloquear el cambio de estado.
La reparación queda registrada en el historial como automática.

## Entrega de WhatsApp al asesor

Al intentar contactar desde el CRM (mensaje, llamada, documento o envío de un
vehículo), el contacto queda en atención humana. El bot no retoma la conversación
cuando el cliente responde, incluso después de reiniciar el servicio, cambiar
de sesión o usar otra presentación del mismo teléfono. El estado es independiente
por empresa y no cambia los bots de Facebook, Instagram ni la web.

Los mensajes entrantes siguen guardándose y se marca el lead con respuesta sin
leer. La primera intervención queda registrada en el historial. Un error al
enviar por WhatsApp no devuelve el contacto al bot automáticamente.

El backend crea la tabla `whatsapp_human_handoffs` al iniciar con su mecanismo
habitual de creación de tablas. Desplegar y reiniciar `autosqp`; no hay que
recrear tablas existentes ni borrar conversaciones.

## Recuperar leads de Soluciones Financieras

En Soluciones Financieras, abrir «Seguimiento → Recuperar al tablero de leads».
El administrador de la empresa o el responsable de Reactivación puede elegir
un asesor/vendedor activo de la misma empresa o usar la asignación automática
configurada. Se respetan los permisos de asignación del rol.

El mismo lead vuelve a «Nuevos», sin duplicarlo ni perder su fecha de ingreso,
datos, archivos o historial. Se retira el equipo de supervisión financiera de
la asignación actual, se registra la recuperación en el historial y se notifica
al asesor comercial. No se permite reabrir una venta cerrada ni repetir la
recuperación de un lead que ya volvió al tablero comercial.

No requiere migración de base de datos. Actualizar el repositorio, compilar
`frontend` y reiniciar el servicio `autosqp`.

## Rama de contado del chatbot de ventas

Web y canales de mensajería comparten la decisión contado/crédito. Se toma de
las respuestas del cliente, no de las preguntas del asistente, y se conserva
aunque el mensaje donde eligió contado ya no esté en los últimos 20 turnos.
Para contado se omiten cuota inicial, reportes, ingresos, ocupación y demás
preguntas del perfil crediticio; se continúa con vehículo y contacto faltante.
La regla también aplica a instrucciones personalizadas de ventas, pero no cambia
el bot de compras de vehículos. Un cambio explícito posterior a crédito permite
retomar ese perfil. Hay una protección de salida para no enviar las preguntas
financieras detectadas en respuestas de contado.

## 🛠️ Tecnologías

### Backend
*   **Python 3.10+**
*   **FastAPI**: Framework web de alto rendimiento.
*   **SQLAlchemy**: ORM para base de datos.
*   **Alembic**: Migraciones de base de datos.
*   **Pydantic**: Validación de datos.

### Frontend
*   **React + Vite**: Desarrollo frontend rápido.
*   **TailwindCSS**: Estilizado utility-first.
*   **Axios**: Cliente HTTP.
*   **Chart.js**: Visualización de datos.

## ⚙️ Instalación y Configuración

### Prerrequisitos
*   Node.js (v18+)
*   Python (v3.10+)
*   Git

### 1. Clonar el repositorio
```bash
git clone https://github.com/yeinerjavier456/autosqp.git
cd autosqp
```

### 2. Configurar Backend
```bash
cd backend
# Crear entorno virtual
python -m venv venv

# Activar entorno (Windows)
.\venv\Scripts\activate
# Activar entorno (Mac/Linux)
# source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor
python -m uvicorn main:app --reload --port 8000
```

### 3. Configurar Frontend
```bash
cd frontend
# Instalar dependencias
npm install

# Iniciar servidor de desarrollo
npm run dev
```

El frontend estará disponible generalmente en `http://localhost:5173`.

## 🚀 Despliegue (Deployment)

Para poner en producción la aplicación por separado:

### Backend (Python)
1. Asegúrate de tener las variables de entorno configuradas en tu servidor (ver `.env`).
2. Instala las dependencias: `pip install -r requirements.txt` (ahora incluye `gunicorn`).
3. Ejecuta con un servidor de producción como Gunicorn (Linux) o Uvicorn:
   ```bash
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
   # O en Windows/Dev:
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```
4. **Nota Importante**: Si despliegas en un dominio real (ej. `mi-api.com`), actualiza `backend/main.py` para permitir el origen del frontend en `CORSMiddleware`.

### Frontend (React)
1. **Configuración de API**: El frontend actualmente apunta a `http://localhost:8000`. 
   - Antes de construir para producción, busca y reemplaza `http://localhost:8000` por la URL de tu backend en producción en la carpeta `src`.
2. Construye la aplicación:
   ```bash
   npm run build
   ```
3. Sube el contenido de la carpeta `dist/` a tu proveedor de hosting estático (Netlify, Vercel, S3, etc.).

## 📦 Estructura del Proyecto

```
autosqp/
├── backend/            # API FastAPI
│   ├── main.py         # Punto de entrada
│   ├── models.py       # Modelos DB
│   ├── schemas.py      # Schemas Pydantic
│   └── ...
├── frontend/           # App React
│   ├── src/
│   │   ├── components/ # Componentes reutilizables
│   │   ├── pages/      # Vistas principales
│   │   └── context/    # Estado global (Auth)
│   └── ...
└── README.md           # Documentación
```

## 🤝 Contribución
Las contribuciones son bienvenidas. Por favor, abre un issue o envía un pull request.
