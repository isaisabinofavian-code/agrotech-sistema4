"""Mensajes acotados: no exponen respuestas crudas, tokens ni credenciales."""
def explicar(error):
    if isinstance(error,ValueError): return str(error)[:200], 'DATOS_INVALIDOS'
    codigo=str(getattr(error,'code',''))
    texto=str(error).casefold()
    if codigo in ('PGRST205','42P01') or 'schema cache' in texto or 'does not exist' in texto:
        return 'Falta una tabla del sistema. Para agenda y escenarios ejecuta SQL 03 en tu proyecto Supabase.', 'TABLA_FALTANTE'
    if codigo in ('42501','PGRST301','PGRST302') or isinstance(error,PermissionError):
        return 'No se pudo acceder con esta sesión. Vuelve a ingresar y revisa el perfil activo y los permisos RLS.', 'SESION_O_PERMISOS'
    if any(x in texto for x in ('timeout','connection','network','connecterror')):
        return 'No se pudo conectar. Comprueba Internet y vuelve a intentarlo.', 'CONEXION'
    return 'No se pudo completar la consulta. Puedes revisar el diagnóstico en Conexión y ayuda.', 'CONSULTA'
