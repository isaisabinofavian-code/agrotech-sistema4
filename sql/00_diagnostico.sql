-- Solo lectura. Ejecutar en SQL Editor y conservar el resultado.
select table_name,column_name,data_type,is_nullable
from information_schema.columns
where table_schema='public' and (table_name like 'tbl_4_m%' or table_name like 'rel_4_m%' or table_name='agro_perfiles')
order by table_name,ordinal_position;
select schemaname,tablename,policyname,roles,cmd,qual,with_check
from pg_policies
where schemaname='public' and (tablename like 'tbl_4_m%' or tablename like 'rel_4_m%' or tablename='agro_perfiles');
select c.relname as tabla,c.relrowsecurity as rls
from pg_class c join pg_namespace n on n.oid=c.relnamespace
where n.nspname='public' and c.relkind='r' and (c.relname like 'tbl_4_m%' or c.relname like 'rel_4_m%');
select conrelid::regclass as tabla,conname,pg_get_constraintdef(oid) as definicion,convalidated as validada
from pg_constraint
where connamespace='public'::regnamespace
and (conrelid::regclass::text like '%tbl_4_m%' or conrelid::regclass::text like '%rel_4_m%')
order by tabla,conname;
