-- Actualización aditiva para la base existente. No borra ni reemplaza tablas.
begin;
do $preflight$
begin
 if to_regclass('public.agro_perfiles') is null
    or to_regprocedure('public.agro_usuario_activo_mvc()') is null then
   raise exception 'Falta el esquema MVC principal. Revisa 00_diagnostico antes de continuar.';
 end if;
end $preflight$;

create table if not exists public.agro_tareas (
 id uuid primary key default gen_random_uuid(),
 usuario_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 titulo text not null check(length(trim(titulo)) between 3 and 100),
 fecha date not null,
 modulo integer not null check(modulo between 1 and 20),
 prioridad text not null check(prioridad in ('Alta','Media','Baja')),
 estado text not null default 'Pendiente' check(estado in ('Pendiente','En curso','Completada','Archivada')),
 nota text not null default '' check(length(nota)<=300),
 legacy_id text,
 creado_en timestamptz not null default now(),
 actualizado_en timestamptz not null default now(),
 unique(usuario_id,legacy_id)
);
create index if not exists agro_tareas_usuario_fecha on public.agro_tareas(usuario_id,fecha);
alter table public.agro_tareas enable row level security;
do $policies$
begin
 if not exists(select 1 from pg_policies where schemaname='public' and tablename='agro_tareas' and policyname='tareas_propias') then
  create policy tareas_propias on public.agro_tareas for all to authenticated
   using(usuario_id=auth.uid() and public.agro_usuario_activo_mvc())
   with check(usuario_id=auth.uid() and public.agro_usuario_activo_mvc());
 end if;
end $policies$;
revoke all on public.agro_tareas from anon;
grant select,insert,update,delete on public.agro_tareas to authenticated;

create table if not exists public.agro_escenarios (
 id uuid primary key default gen_random_uuid(),
 usuario_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 tipo text not null check(tipo in ('Riego','Cosecha','Costos')),
 datos jsonb not null check(jsonb_typeof(datos)='object'),
 creado_en timestamptz not null default now()
);
create index if not exists agro_escenarios_usuario_fecha on public.agro_escenarios(usuario_id,creado_en desc);
alter table public.agro_escenarios enable row level security;
do $policies$
begin
 if not exists(select 1 from pg_policies where schemaname='public' and tablename='agro_escenarios' and policyname='escenarios_propios') then
  create policy escenarios_propios on public.agro_escenarios for all to authenticated
   using(usuario_id=auth.uid() and public.agro_usuario_activo_mvc())
   with check(usuario_id=auth.uid() and public.agro_usuario_activo_mvc());
 end if;
end $policies$;
revoke all on public.agro_escenarios from anon;
grant select,insert,update,delete on public.agro_escenarios to authenticated;
commit;
