-- AGROTECH MVC / instalación limpia. No borra tablas ni datos.
-- Ejecutar solo en proyecto nuevo: aborta si ya existe alguna tabla objetivo.
begin;
do $$
declare n integer;
begin
  if to_regclass('public.agro_perfiles') is not null or to_regclass('public.tbl_4_m17_pdf_log') is not null then
    raise exception 'Ya hay tablas AGROTECH. Utiliza diagnóstico y migración compatible.';
  end if;
  for n in 1..20 loop
    if to_regclass(format('public.tbl_4_m%s_base',n)) is not null
       or to_regclass(format('public.tbl_4_m%s_config',n)) is not null
       or to_regclass(format('public.rel_4_m%s_entidad',n)) is not null then
      raise exception 'Módulo % ya existe. No se modificó ninguna tabla.',n;
    end if;
  end loop;
end $$;
create table public.agro_perfiles (
  id uuid primary key references auth.users(id) on delete cascade,
  nombre text not null default '',
  rol text not null default 'usuario' check (rol in ('usuario','administrador')),
  activo boolean not null default true,
  creado_en timestamptz not null default now()
);
alter table public.agro_perfiles enable row level security;
create policy perfil_propio on public.agro_perfiles for select to authenticated using (id=auth.uid());
grant select on public.agro_perfiles to authenticated;
create function public.agro_crear_perfil_mvc() returns trigger language plpgsql security definer set search_path='' as $$
begin
  insert into public.agro_perfiles(id,nombre)
  values(new.id,coalesce(new.raw_user_meta_data->>'full_name',''))
  on conflict(id) do nothing;
  return new;
end $$;
create trigger agro_perfil_mvc after insert on auth.users for each row execute function public.agro_crear_perfil_mvc();
insert into public.agro_perfiles(id,nombre)
select id,coalesce(raw_user_meta_data->>'full_name','') from auth.users on conflict(id) do nothing;
create function public.agro_usuario_activo_mvc() returns boolean language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.agro_perfiles p where p.id=auth.uid() and p.activo);
$$;
revoke all on function public.agro_usuario_activo_mvc() from public;
grant execute on function public.agro_usuario_activo_mvc() to authenticated;

-- Módulo 1: entidad, configuración y relación.
create table public.tbl_4_m1_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m1_config (
 id uuid primary key default gen_random_uuid(),
 m1_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m1_id,creado_por) references public.tbl_4_m1_base(id,creado_por) on delete cascade,
 unique(m1_id,parametro,version)
);
create table public.rel_4_m1_entidad (
 id uuid primary key default gen_random_uuid(),
 m1_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m1_id,creado_por) references public.tbl_4_m1_base(id,creado_por) on delete cascade,
 unique(m1_id,usuario_id)
);
create index on public.tbl_4_m1_base(creado_por,fecha);
create index on public.tbl_4_m1_config(m1_id);
create index on public.rel_4_m1_entidad(m1_id);
alter table public.tbl_4_m1_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m1_base to authenticated;
create policy tbl_4_m1_base_propio on public.tbl_4_m1_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m1_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m1_config to authenticated;
create policy tbl_4_m1_config_propio on public.tbl_4_m1_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m1_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m1_entidad to authenticated;
create policy rel_4_m1_entidad_propio on public.rel_4_m1_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 2: entidad, configuración y relación.
create table public.tbl_4_m2_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m2_config (
 id uuid primary key default gen_random_uuid(),
 m2_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m2_id,creado_por) references public.tbl_4_m2_base(id,creado_por) on delete cascade,
 unique(m2_id,parametro,version)
);
create table public.rel_4_m2_entidad (
 id uuid primary key default gen_random_uuid(),
 m2_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m2_id,creado_por) references public.tbl_4_m2_base(id,creado_por) on delete cascade,
 unique(m2_id,usuario_id)
);
create index on public.tbl_4_m2_base(creado_por,fecha);
create index on public.tbl_4_m2_config(m2_id);
create index on public.rel_4_m2_entidad(m2_id);
alter table public.tbl_4_m2_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m2_base to authenticated;
create policy tbl_4_m2_base_propio on public.tbl_4_m2_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m2_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m2_config to authenticated;
create policy tbl_4_m2_config_propio on public.tbl_4_m2_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m2_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m2_entidad to authenticated;
create policy rel_4_m2_entidad_propio on public.rel_4_m2_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 3: entidad, configuración y relación.
create table public.tbl_4_m3_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m3_config (
 id uuid primary key default gen_random_uuid(),
 m3_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m3_id,creado_por) references public.tbl_4_m3_base(id,creado_por) on delete cascade,
 unique(m3_id,parametro,version)
);
create table public.rel_4_m3_entidad (
 id uuid primary key default gen_random_uuid(),
 m3_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m3_id,creado_por) references public.tbl_4_m3_base(id,creado_por) on delete cascade,
 unique(m3_id,usuario_id)
);
create index on public.tbl_4_m3_base(creado_por,fecha);
create index on public.tbl_4_m3_config(m3_id);
create index on public.rel_4_m3_entidad(m3_id);
alter table public.tbl_4_m3_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m3_base to authenticated;
create policy tbl_4_m3_base_propio on public.tbl_4_m3_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m3_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m3_config to authenticated;
create policy tbl_4_m3_config_propio on public.tbl_4_m3_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m3_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m3_entidad to authenticated;
create policy rel_4_m3_entidad_propio on public.rel_4_m3_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 4: entidad, configuración y relación.
create table public.tbl_4_m4_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m4_config (
 id uuid primary key default gen_random_uuid(),
 m4_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m4_id,creado_por) references public.tbl_4_m4_base(id,creado_por) on delete cascade,
 unique(m4_id,parametro,version)
);
create table public.rel_4_m4_entidad (
 id uuid primary key default gen_random_uuid(),
 m4_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m4_id,creado_por) references public.tbl_4_m4_base(id,creado_por) on delete cascade,
 unique(m4_id,usuario_id)
);
create index on public.tbl_4_m4_base(creado_por,fecha);
create index on public.tbl_4_m4_config(m4_id);
create index on public.rel_4_m4_entidad(m4_id);
alter table public.tbl_4_m4_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m4_base to authenticated;
create policy tbl_4_m4_base_propio on public.tbl_4_m4_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m4_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m4_config to authenticated;
create policy tbl_4_m4_config_propio on public.tbl_4_m4_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m4_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m4_entidad to authenticated;
create policy rel_4_m4_entidad_propio on public.rel_4_m4_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 5: entidad, configuración y relación.
create table public.tbl_4_m5_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m5_config (
 id uuid primary key default gen_random_uuid(),
 m5_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m5_id,creado_por) references public.tbl_4_m5_base(id,creado_por) on delete cascade,
 unique(m5_id,parametro,version)
);
create table public.rel_4_m5_entidad (
 id uuid primary key default gen_random_uuid(),
 m5_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m5_id,creado_por) references public.tbl_4_m5_base(id,creado_por) on delete cascade,
 unique(m5_id,usuario_id)
);
create index on public.tbl_4_m5_base(creado_por,fecha);
create index on public.tbl_4_m5_config(m5_id);
create index on public.rel_4_m5_entidad(m5_id);
alter table public.tbl_4_m5_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m5_base to authenticated;
create policy tbl_4_m5_base_propio on public.tbl_4_m5_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m5_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m5_config to authenticated;
create policy tbl_4_m5_config_propio on public.tbl_4_m5_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m5_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m5_entidad to authenticated;
create policy rel_4_m5_entidad_propio on public.rel_4_m5_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 6: entidad, configuración y relación.
create table public.tbl_4_m6_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m6_config (
 id uuid primary key default gen_random_uuid(),
 m6_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m6_id,creado_por) references public.tbl_4_m6_base(id,creado_por) on delete cascade,
 unique(m6_id,parametro,version)
);
create table public.rel_4_m6_entidad (
 id uuid primary key default gen_random_uuid(),
 m6_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m6_id,creado_por) references public.tbl_4_m6_base(id,creado_por) on delete cascade,
 unique(m6_id,usuario_id)
);
create index on public.tbl_4_m6_base(creado_por,fecha);
create index on public.tbl_4_m6_config(m6_id);
create index on public.rel_4_m6_entidad(m6_id);
alter table public.tbl_4_m6_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m6_base to authenticated;
create policy tbl_4_m6_base_propio on public.tbl_4_m6_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m6_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m6_config to authenticated;
create policy tbl_4_m6_config_propio on public.tbl_4_m6_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m6_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m6_entidad to authenticated;
create policy rel_4_m6_entidad_propio on public.rel_4_m6_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 7: entidad, configuración y relación.
create table public.tbl_4_m7_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m7_config (
 id uuid primary key default gen_random_uuid(),
 m7_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m7_id,creado_por) references public.tbl_4_m7_base(id,creado_por) on delete cascade,
 unique(m7_id,parametro,version)
);
create table public.rel_4_m7_entidad (
 id uuid primary key default gen_random_uuid(),
 m7_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m7_id,creado_por) references public.tbl_4_m7_base(id,creado_por) on delete cascade,
 unique(m7_id,usuario_id)
);
create index on public.tbl_4_m7_base(creado_por,fecha);
create index on public.tbl_4_m7_config(m7_id);
create index on public.rel_4_m7_entidad(m7_id);
alter table public.tbl_4_m7_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m7_base to authenticated;
create policy tbl_4_m7_base_propio on public.tbl_4_m7_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m7_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m7_config to authenticated;
create policy tbl_4_m7_config_propio on public.tbl_4_m7_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m7_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m7_entidad to authenticated;
create policy rel_4_m7_entidad_propio on public.rel_4_m7_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 8: entidad, configuración y relación.
create table public.tbl_4_m8_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m8_config (
 id uuid primary key default gen_random_uuid(),
 m8_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m8_id,creado_por) references public.tbl_4_m8_base(id,creado_por) on delete cascade,
 unique(m8_id,parametro,version)
);
create table public.rel_4_m8_entidad (
 id uuid primary key default gen_random_uuid(),
 m8_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m8_id,creado_por) references public.tbl_4_m8_base(id,creado_por) on delete cascade,
 unique(m8_id,usuario_id)
);
create index on public.tbl_4_m8_base(creado_por,fecha);
create index on public.tbl_4_m8_config(m8_id);
create index on public.rel_4_m8_entidad(m8_id);
alter table public.tbl_4_m8_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m8_base to authenticated;
create policy tbl_4_m8_base_propio on public.tbl_4_m8_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m8_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m8_config to authenticated;
create policy tbl_4_m8_config_propio on public.tbl_4_m8_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m8_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m8_entidad to authenticated;
create policy rel_4_m8_entidad_propio on public.rel_4_m8_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 9: entidad, configuración y relación.
create table public.tbl_4_m9_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m9_config (
 id uuid primary key default gen_random_uuid(),
 m9_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m9_id,creado_por) references public.tbl_4_m9_base(id,creado_por) on delete cascade,
 unique(m9_id,parametro,version)
);
create table public.rel_4_m9_entidad (
 id uuid primary key default gen_random_uuid(),
 m9_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m9_id,creado_por) references public.tbl_4_m9_base(id,creado_por) on delete cascade,
 unique(m9_id,usuario_id)
);
create index on public.tbl_4_m9_base(creado_por,fecha);
create index on public.tbl_4_m9_config(m9_id);
create index on public.rel_4_m9_entidad(m9_id);
alter table public.tbl_4_m9_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m9_base to authenticated;
create policy tbl_4_m9_base_propio on public.tbl_4_m9_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m9_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m9_config to authenticated;
create policy tbl_4_m9_config_propio on public.tbl_4_m9_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m9_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m9_entidad to authenticated;
create policy rel_4_m9_entidad_propio on public.rel_4_m9_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 10: entidad, configuración y relación.
create table public.tbl_4_m10_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m10_config (
 id uuid primary key default gen_random_uuid(),
 m10_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m10_id,creado_por) references public.tbl_4_m10_base(id,creado_por) on delete cascade,
 unique(m10_id,parametro,version)
);
create table public.rel_4_m10_entidad (
 id uuid primary key default gen_random_uuid(),
 m10_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m10_id,creado_por) references public.tbl_4_m10_base(id,creado_por) on delete cascade,
 unique(m10_id,usuario_id)
);
create index on public.tbl_4_m10_base(creado_por,fecha);
create index on public.tbl_4_m10_config(m10_id);
create index on public.rel_4_m10_entidad(m10_id);
alter table public.tbl_4_m10_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m10_base to authenticated;
create policy tbl_4_m10_base_propio on public.tbl_4_m10_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m10_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m10_config to authenticated;
create policy tbl_4_m10_config_propio on public.tbl_4_m10_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m10_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m10_entidad to authenticated;
create policy rel_4_m10_entidad_propio on public.rel_4_m10_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 11: entidad, configuración y relación.
create table public.tbl_4_m11_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m11_config (
 id uuid primary key default gen_random_uuid(),
 m11_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m11_id,creado_por) references public.tbl_4_m11_base(id,creado_por) on delete cascade,
 unique(m11_id,parametro,version)
);
create table public.rel_4_m11_entidad (
 id uuid primary key default gen_random_uuid(),
 m11_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m11_id,creado_por) references public.tbl_4_m11_base(id,creado_por) on delete cascade,
 unique(m11_id,usuario_id)
);
create index on public.tbl_4_m11_base(creado_por,fecha);
create index on public.tbl_4_m11_config(m11_id);
create index on public.rel_4_m11_entidad(m11_id);
alter table public.tbl_4_m11_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m11_base to authenticated;
create policy tbl_4_m11_base_propio on public.tbl_4_m11_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m11_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m11_config to authenticated;
create policy tbl_4_m11_config_propio on public.tbl_4_m11_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m11_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m11_entidad to authenticated;
create policy rel_4_m11_entidad_propio on public.rel_4_m11_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 12: entidad, configuración y relación.
create table public.tbl_4_m12_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m12_config (
 id uuid primary key default gen_random_uuid(),
 m12_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m12_id,creado_por) references public.tbl_4_m12_base(id,creado_por) on delete cascade,
 unique(m12_id,parametro,version)
);
create table public.rel_4_m12_entidad (
 id uuid primary key default gen_random_uuid(),
 m12_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m12_id,creado_por) references public.tbl_4_m12_base(id,creado_por) on delete cascade,
 unique(m12_id,usuario_id)
);
create index on public.tbl_4_m12_base(creado_por,fecha);
create index on public.tbl_4_m12_config(m12_id);
create index on public.rel_4_m12_entidad(m12_id);
alter table public.tbl_4_m12_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m12_base to authenticated;
create policy tbl_4_m12_base_propio on public.tbl_4_m12_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m12_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m12_config to authenticated;
create policy tbl_4_m12_config_propio on public.tbl_4_m12_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m12_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m12_entidad to authenticated;
create policy rel_4_m12_entidad_propio on public.rel_4_m12_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 13: entidad, configuración y relación.
create table public.tbl_4_m13_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m13_config (
 id uuid primary key default gen_random_uuid(),
 m13_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m13_id,creado_por) references public.tbl_4_m13_base(id,creado_por) on delete cascade,
 unique(m13_id,parametro,version)
);
create table public.rel_4_m13_entidad (
 id uuid primary key default gen_random_uuid(),
 m13_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m13_id,creado_por) references public.tbl_4_m13_base(id,creado_por) on delete cascade,
 unique(m13_id,usuario_id)
);
create index on public.tbl_4_m13_base(creado_por,fecha);
create index on public.tbl_4_m13_config(m13_id);
create index on public.rel_4_m13_entidad(m13_id);
alter table public.tbl_4_m13_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m13_base to authenticated;
create policy tbl_4_m13_base_propio on public.tbl_4_m13_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m13_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m13_config to authenticated;
create policy tbl_4_m13_config_propio on public.tbl_4_m13_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m13_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m13_entidad to authenticated;
create policy rel_4_m13_entidad_propio on public.rel_4_m13_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 14: entidad, configuración y relación.
create table public.tbl_4_m14_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m14_config (
 id uuid primary key default gen_random_uuid(),
 m14_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m14_id,creado_por) references public.tbl_4_m14_base(id,creado_por) on delete cascade,
 unique(m14_id,parametro,version)
);
create table public.rel_4_m14_entidad (
 id uuid primary key default gen_random_uuid(),
 m14_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m14_id,creado_por) references public.tbl_4_m14_base(id,creado_por) on delete cascade,
 unique(m14_id,usuario_id)
);
create index on public.tbl_4_m14_base(creado_por,fecha);
create index on public.tbl_4_m14_config(m14_id);
create index on public.rel_4_m14_entidad(m14_id);
alter table public.tbl_4_m14_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m14_base to authenticated;
create policy tbl_4_m14_base_propio on public.tbl_4_m14_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m14_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m14_config to authenticated;
create policy tbl_4_m14_config_propio on public.tbl_4_m14_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m14_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m14_entidad to authenticated;
create policy rel_4_m14_entidad_propio on public.rel_4_m14_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 15: entidad, configuración y relación.
create table public.tbl_4_m15_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m15_config (
 id uuid primary key default gen_random_uuid(),
 m15_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m15_id,creado_por) references public.tbl_4_m15_base(id,creado_por) on delete cascade,
 unique(m15_id,parametro,version)
);
create table public.rel_4_m15_entidad (
 id uuid primary key default gen_random_uuid(),
 m15_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m15_id,creado_por) references public.tbl_4_m15_base(id,creado_por) on delete cascade,
 unique(m15_id,usuario_id)
);
create index on public.tbl_4_m15_base(creado_por,fecha);
create index on public.tbl_4_m15_config(m15_id);
create index on public.rel_4_m15_entidad(m15_id);
alter table public.tbl_4_m15_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m15_base to authenticated;
create policy tbl_4_m15_base_propio on public.tbl_4_m15_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m15_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m15_config to authenticated;
create policy tbl_4_m15_config_propio on public.tbl_4_m15_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m15_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m15_entidad to authenticated;
create policy rel_4_m15_entidad_propio on public.rel_4_m15_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 16: entidad, configuración y relación.
create table public.tbl_4_m16_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m16_config (
 id uuid primary key default gen_random_uuid(),
 m16_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m16_id,creado_por) references public.tbl_4_m16_base(id,creado_por) on delete cascade,
 unique(m16_id,parametro,version)
);
create table public.rel_4_m16_entidad (
 id uuid primary key default gen_random_uuid(),
 m16_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m16_id,creado_por) references public.tbl_4_m16_base(id,creado_por) on delete cascade,
 unique(m16_id,usuario_id)
);
create index on public.tbl_4_m16_base(creado_por,fecha);
create index on public.tbl_4_m16_config(m16_id);
create index on public.rel_4_m16_entidad(m16_id);
alter table public.tbl_4_m16_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m16_base to authenticated;
create policy tbl_4_m16_base_propio on public.tbl_4_m16_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m16_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m16_config to authenticated;
create policy tbl_4_m16_config_propio on public.tbl_4_m16_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m16_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m16_entidad to authenticated;
create policy rel_4_m16_entidad_propio on public.rel_4_m16_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 17: entidad, configuración y relación.
create table public.tbl_4_m17_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m17_config (
 id uuid primary key default gen_random_uuid(),
 m17_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m17_id,creado_por) references public.tbl_4_m17_base(id,creado_por) on delete cascade,
 unique(m17_id,parametro,version)
);
create table public.rel_4_m17_entidad (
 id uuid primary key default gen_random_uuid(),
 m17_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m17_id,creado_por) references public.tbl_4_m17_base(id,creado_por) on delete cascade,
 unique(m17_id,usuario_id)
);
create index on public.tbl_4_m17_base(creado_por,fecha);
create index on public.tbl_4_m17_config(m17_id);
create index on public.rel_4_m17_entidad(m17_id);
alter table public.tbl_4_m17_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m17_base to authenticated;
create policy tbl_4_m17_base_propio on public.tbl_4_m17_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m17_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m17_config to authenticated;
create policy tbl_4_m17_config_propio on public.tbl_4_m17_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m17_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m17_entidad to authenticated;
create policy rel_4_m17_entidad_propio on public.rel_4_m17_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 18: entidad, configuración y relación.
create table public.tbl_4_m18_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m18_config (
 id uuid primary key default gen_random_uuid(),
 m18_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m18_id,creado_por) references public.tbl_4_m18_base(id,creado_por) on delete cascade,
 unique(m18_id,parametro,version)
);
create table public.rel_4_m18_entidad (
 id uuid primary key default gen_random_uuid(),
 m18_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m18_id,creado_por) references public.tbl_4_m18_base(id,creado_por) on delete cascade,
 unique(m18_id,usuario_id)
);
create index on public.tbl_4_m18_base(creado_por,fecha);
create index on public.tbl_4_m18_config(m18_id);
create index on public.rel_4_m18_entidad(m18_id);
alter table public.tbl_4_m18_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m18_base to authenticated;
create policy tbl_4_m18_base_propio on public.tbl_4_m18_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m18_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m18_config to authenticated;
create policy tbl_4_m18_config_propio on public.tbl_4_m18_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m18_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m18_entidad to authenticated;
create policy rel_4_m18_entidad_propio on public.rel_4_m18_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 19: entidad, configuración y relación.
create table public.tbl_4_m19_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m19_config (
 id uuid primary key default gen_random_uuid(),
 m19_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m19_id,creado_por) references public.tbl_4_m19_base(id,creado_por) on delete cascade,
 unique(m19_id,parametro,version)
);
create table public.rel_4_m19_entidad (
 id uuid primary key default gen_random_uuid(),
 m19_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m19_id,creado_por) references public.tbl_4_m19_base(id,creado_por) on delete cascade,
 unique(m19_id,usuario_id)
);
create index on public.tbl_4_m19_base(creado_por,fecha);
create index on public.tbl_4_m19_config(m19_id);
create index on public.rel_4_m19_entidad(m19_id);
alter table public.tbl_4_m19_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m19_base to authenticated;
create policy tbl_4_m19_base_propio on public.tbl_4_m19_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m19_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m19_config to authenticated;
create policy tbl_4_m19_config_propio on public.tbl_4_m19_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m19_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m19_entidad to authenticated;
create policy rel_4_m19_entidad_propio on public.rel_4_m19_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

-- Módulo 20: entidad, configuración y relación.
create table public.tbl_4_m20_base (
 id uuid primary key default gen_random_uuid(),
 codigo text not null unique check(length(trim(codigo))>0),
 descripcion text not null check(length(trim(descripcion))>0),
 estatus_id text not null default 'Activo' check(estatus_id in ('Activo','Pendiente','Finalizado','Inactivo')),
 created_at timestamptz not null default now(),
 fecha date not null default current_date,
 datos jsonb not null default '{}'::jsonb check(jsonb_typeof(datos)='object'),
 creado_por uuid not null references auth.users(id) on delete restrict,
 unique(id,creado_por)
);
create table public.tbl_4_m20_config (
 id uuid primary key default gen_random_uuid(),
 m20_id uuid not null,
 parametro text not null check(length(trim(parametro))>0),
 valor text not null,
 version integer not null default 1 check(version>0),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m20_id,creado_por) references public.tbl_4_m20_base(id,creado_por) on delete cascade,
 unique(m20_id,parametro,version)
);
create table public.rel_4_m20_entidad (
 id uuid primary key default gen_random_uuid(),
 m20_id uuid not null,
 usuario_id uuid not null references auth.users(id) on delete cascade,
 fecha_asignacion timestamptz not null default now(),
 estado text not null default 'Activo' check(estado in ('Activo','Pendiente','Finalizado','Inactivo')),
 creado_por uuid not null references auth.users(id) on delete restrict,
 foreign key(m20_id,creado_por) references public.tbl_4_m20_base(id,creado_por) on delete cascade,
 unique(m20_id,usuario_id)
);
create index on public.tbl_4_m20_base(creado_por,fecha);
create index on public.tbl_4_m20_config(m20_id);
create index on public.rel_4_m20_entidad(m20_id);
alter table public.tbl_4_m20_base enable row level security;
grant select,insert,update,delete on public.tbl_4_m20_base to authenticated;
create policy tbl_4_m20_base_propio on public.tbl_4_m20_base for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.tbl_4_m20_config enable row level security;
grant select,insert,update,delete on public.tbl_4_m20_config to authenticated;
create policy tbl_4_m20_config_propio on public.tbl_4_m20_config for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc());
alter table public.rel_4_m20_entidad enable row level security;
grant select,insert,update,delete on public.rel_4_m20_entidad to authenticated;
create policy rel_4_m20_entidad_propio on public.rel_4_m20_entidad for all to authenticated
using(creado_por=auth.uid() and public.agro_usuario_activo_mvc())
with check(creado_por=auth.uid() and public.agro_usuario_activo_mvc() and usuario_id=auth.uid());

create table public.tbl_4_m17_pdf_log (
 id uuid primary key default gen_random_uuid(),
 tipo_reporte text not null,
 modulo_origen integer not null check(modulo_origen between 1 and 10),
 hash_sha256 text not null check(hash_sha256 ~ '^[0-9a-f]{64}$'),
 archivo_sha256 text check(archivo_sha256 ~ '^[0-9a-f]{64}$'),
 usuario_id uuid not null references auth.users(id) on delete restrict,
 snapshot jsonb not null,
 created_at timestamptz not null default now()
);
alter table public.tbl_4_m17_pdf_log enable row level security;
grant select,insert on public.tbl_4_m17_pdf_log to authenticated;
grant update(archivo_sha256) on public.tbl_4_m17_pdf_log to authenticated;
create policy pdf_propio on public.tbl_4_m17_pdf_log for all to authenticated
using(usuario_id=auth.uid() and public.agro_usuario_activo_mvc())
with check(usuario_id=auth.uid() and public.agro_usuario_activo_mvc());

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
