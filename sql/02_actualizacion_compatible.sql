-- Actualización aditiva para el esquema usado por el app.py anterior.
-- No borra registros ni sustituye políticas existentes.
-- Si alguna comprobación falla, toda la transacción se revierte.
begin;
do $$
declare n integer; nombre text; columna text;
begin
  if to_regclass('public.agro_perfiles') is null or to_regclass('public.tbl_4_m17_pdf_log') is null then
    raise exception 'Faltan perfiles o log. Revisa el esquema; no se puede actualizar automáticamente.';
  end if;
  for n in 1..20 loop
    nombre:=format('tbl_4_m%s_base',n);
    foreach columna in array array['id','codigo','descripcion','estatus_id','created_at','fecha','datos','creado_por'] loop
      if not exists(select 1 from information_schema.columns c where c.table_schema='public' and c.table_name=nombre and c.column_name=columna) then
        raise exception 'Falta %.%. No se aplicó la actualización.',nombre,columna;
      end if;
    end loop;
    nombre:=format('tbl_4_m%s_config',n);
    foreach columna in array array['id',format('m%s_id',n),'parametro','valor','version','creado_por'] loop
      if not exists(select 1 from information_schema.columns c where c.table_schema='public' and c.table_name=nombre and c.column_name=columna) then
        raise exception 'Falta %.%. No se aplicó la actualización.',nombre,columna;
      end if;
    end loop;
    nombre:=format('rel_4_m%s_entidad',n);
    foreach columna in array array['id',format('m%s_id',n),'usuario_id','fecha_asignacion','estado','creado_por'] loop
      if not exists(select 1 from information_schema.columns c where c.table_schema='public' and c.table_name=nombre and c.column_name=columna) then
        raise exception 'Falta %.%. No se aplicó la actualización.',nombre,columna;
      end if;
    end loop;
  end loop;
end $$;
alter table public.tbl_4_m17_pdf_log add column if not exists modulo_origen integer;
alter table public.tbl_4_m17_pdf_log add column if not exists archivo_sha256 text;
alter table public.tbl_4_m17_pdf_log add column if not exists snapshot jsonb;
grant select,insert on public.tbl_4_m17_pdf_log to authenticated;
grant update(archivo_sha256) on public.tbl_4_m17_pdf_log to authenticated;

-- Bucket privado para fotos; los bytes no se guardan en los tokens de acceso.
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values('agrotech-avatares','agrotech-avatares',false,5242880,array['image/jpeg'])
on conflict(id) do nothing;
do $avatar_setup$
begin
 if not exists(select 1 from pg_policies where schemaname='storage' and tablename='objects' and policyname='agrotech_avatar_propietario') then
   execute $policy$create policy agrotech_avatar_propietario on storage.objects
   for all to authenticated
   using(bucket_id='agrotech-avatares' and (storage.foldername(name))[1]=auth.uid()::text)
   with check(bucket_id='agrotech-avatares' and (storage.foldername(name))[1]=auth.uid()::text)$policy$;
 end if;
end $avatar_setup$;

commit;
-- La migración no certifica las claves foráneas ni las políticas previas:
-- revisa 00_diagnostico.sql antes de considerar el esquema aprobado.
