# AGROTECH · Aplicación web

Aplicación Streamlit con 20 módulos MVC y Supabase Auth, base de datos y Storage.

## Publicar gratis

1. Sube esta carpeta a un repositorio de GitHub, preferiblemente privado.
2. En Streamlit Community Cloud crea una app desde ese repositorio.
3. Elige rama `main`, archivo `app.py` y Python 3.13.
4. En Advanced settings > Secrets configura `SUPABASE_URL` y `SUPABASE_KEY`
   con los valores de tu archivo local `.streamlit/secrets.toml`.
   No subas ese archivo al repositorio. Usa la URL base y la clave pública.
5. Pulsa Deploy y espera a que aparezca el formulario de acceso.

Cada visitante necesita su propia cuenta de la aplicación. La demostración usa
datos ficticios separados. No compartas una cuenta de administrador.
El SQL se administra en Supabase, no se ejecuta durante el despliegue.

## Conexión comprobada el 02/12/2026

Supabase Auth respondió HTTP 200. Las 62 tablas principales respondieron a
consultas de cero filas; agenda y escenarios respondieron con acceso restringido
para visitantes anónimos (42501), en lugar de tabla inexistente.
No se probaron escrituras autenticadas en esta comprobación.

## Ejecutar localmente

Instala requirements.txt, configura tus secretos y ejecuta:

    python -m streamlit run app.py

Pruebas:

    python -m unittest discover -s tests -v

El proyecto conserva diez PDF de ejemplo en ejemplos_pdf. Lee
manuales/REPORTES_CORREGIDOS.txt para recorrer los reportes.
