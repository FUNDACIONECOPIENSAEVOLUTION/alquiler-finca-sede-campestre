# ECOHOST · Finca sede campestre
Panel de tarifas de Fundación Ecopiensa Evolution. Versión 0.2. El repositorio es público: no almacene contraseñas, claves API, enlaces privados iCal ni datos de huéspedes.

## Uso
- Abra index.html o publique la rama main en GitHub Pages (Settings > Pages > Deploy from branch > main / root). En Pages se edita y exporta el tarifario local, pero NO se publican precios en OTAs.
- Para el conector local, clone el repositorio y ejecute `python3 server.py` (en Windows: `py server.py`). Abra http://127.0.0.1:8765. No requiere dependencias externas. No exponga el puerto en Internet.
- La tarifa se guarda en el navegador; exporte JSON/CSV para respaldo. Cada origen/navegador tiene datos separados. No existe base de datos multiusuario todavía.
- Tarifas autorizadas: 31/12/2026 COP 3.000.000 inicial (editable con confirmación si baja del mínimo anterior); 01/01/2027 COP 1.000.000. Paquete exacto entrada 30/12/2026 salida 03/01/2027 COP 4.000.000, solo cotizador; no distribuir como descuento general. Otras fechas quedan sin definir. Calendario mensual navegable, selección de una noche o rangos, edición del paquete y actualización inmediata local. Los cambios conservan el almacenamiento de v0.1. No se modifica ninguna reserva existente.

## Publicar precios reales (opcional; requiere cuenta)
Booking.com y Airbnb requieren proveedor autorizado y mapeo. Se implementó un conector experimental Channex API, no una conexión activa. Channex es de pago y requiere onboarding/certificación y autorización de canales. No se contrata nada automáticamente. Alternativas: otro channel manager aprobado, o actualizar manualmente. iCal solo bloquea fechas; no sincroniza precios y tiene retrasos.
1. Crear cuenta de prueba y mapear finca completa como una unidad; confirmar planes de tarifa independientes y moneda COP. No usar plan derivado sin comprobar su comportamiento.
2. Configurar variables de entorno en terminal local: ECOHOST_MODE=staging, CHANNEX_API_KEY, CHANNEX_PROPERTY_ID, CHANNEX_RATE_PLAN_IDS (UUID separados por coma sin espacios), ECOHOST_PLAN_CURRENCY=COP. Nunca pegarlas en GitHub ni en HTML.
3. Iniciar servidor. Guardar tarifa y pulsar Enviar tarifas al gestor. El servidor envía un lote a /api/v1/restrictions. La respuesta con IDs de tareas solo acredita recepción por gestor; comprobar distribución y precio en cada OTA antes de afirmar sincronización. Una respuesta con advertencias, error o timeout puede haber aplicado cambios parciales: revisar antes de reintentar.
4. Solo después de pruebas y aprobación de conexión comercial: ECOHOST_MODE=production y ECOHOST_LIVE_APPROVED=yes. Revisar en el gestor que todos los canales y planes correspondan a la finca. No se habilita producción por defecto.
5. El paquete exacto no se envía a esta API de precios diarios. Configurarlo mediante oferta especial o plan de estancia compatible y verificar total/fechas antes de publicarlo.

## Fuentes oficiales
- https://developers.booking.com/connectivity/docs
- https://www.airbnb.com/help/article/3304
- https://www.airbnb.com/help/article/99
- https://docs.channex.io/api-v.1-documentation/ari
- https://channex.io/pricing
- https://channex.io/connect-first-property

## Siguientes fases
Sincronizar inventario y reservas/cancelaciones de Booking, Airbnb, Vrbo y otros canales mediante webhooks autorizados, evitar conflictos de una sola unidad, conciliación de comisiones, autenticación y auditoría centralizada; modelos 3D de EcoBlender y publicidad fiel a la finca; motor de venta directa con disponibilidad confirmada. Hasta completar esa fase, NO aceptar reservas automáticas ni confiar en disponibilidad de este panel. 
