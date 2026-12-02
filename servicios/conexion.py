def conectar(url, clave):
    from supabase import create_client
    return create_client(url.rstrip("/").removesuffix("/rest/v1"), clave)
