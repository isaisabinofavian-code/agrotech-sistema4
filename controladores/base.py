"""Reglas comunes de los controladores. No importa Streamlit ni Supabase."""
from datetime import date
from math import isfinite
from config.modulos import CAMPOS, NUMERICOS

ESTADOS = ("Activo", "Pendiente", "Finalizado", "Inactivo")

class ControladorBase:
    modulo = 0
    obligatorios = ()
    positivos = ()
    calculo = None

    def __init__(self, modelo, usuario):
        self.modelo = modelo
        self.usuario = usuario

    def listar(self, tipo="base"):
        return self.modelo.listar(tipo)

    def fecha(self, valor):
        try:
            return date.fromisoformat(str(valor)[:10]).isoformat()
        except (TypeError, ValueError):
            raise ValueError("Fecha inválida. Utiliza AAAA-MM-DD.")

    def validar_datos(self, datos):
        salida = dict(datos or {})
        for campo in self.obligatorios:
            if salida.get(campo) is None or str(salida[campo]).strip() == "":
                raise ValueError(f"Completa: {campo.replace('_', ' ')}.")
        for campo in CAMPOS[self.modulo]:
            valor = salida.get(campo)
            if valor in (None, ""):
                salida.pop(campo, None)
                continue
            if campo in NUMERICOS:
                try:
                    numero = float(valor)
                except (TypeError, ValueError):
                    raise ValueError(f"{campo}: introduce un número.")
                if not isfinite(numero):
                    raise ValueError(f"{campo}: número inválido.")
                if campo != "temperatura_c" and numero < 0:
                    raise ValueError(f"{campo}: no puede ser negativo.")
                if campo in self.positivos and numero <= 0:
                    raise ValueError(f"{campo}: debe ser mayor que cero.")
                if campo == "humedad_pct" and numero > 100:
                    raise ValueError("La humedad no puede superar 100%.")
                salida[campo] = numero
            elif campo.startswith("fecha") or campo == "fecha":
                salida[campo] = self.fecha(valor)
            elif isinstance(valor, str):
                salida[campo] = valor.strip()
        return self.reglas(salida)

    def reglas(self, datos):
        if self.calculo == "rendimiento":
            datos["rendimiento_t_ha"] = round(datos["toneladas"] / datos["hectareas"], 4)
        elif self.calculo == "stock":
            if datos["salidas"] > datos["entradas"]:
                raise ValueError("Las salidas superan las entradas de este registro.")
            datos["stock"] = datos["entradas"] - datos["salidas"]
        elif self.calculo == "agua":
            datos["eficiencia_kg_m3"] = round(datos["toneladas"] * 1000 / datos["agua_m3"], 4)
        return datos

    def validar_registro(self, codigo, descripcion, estado, fecha, datos):
        if not str(codigo).strip() or not str(descripcion).strip():
            raise ValueError("Código y descripción son obligatorios.")
        if estado not in ESTADOS:
            raise ValueError("Estado no permitido.")
        return {
            "codigo": str(codigo).strip(),
            "descripcion": str(descripcion).strip(),
            "estatus_id": estado,
            "fecha": self.fecha(fecha),
            "datos": self.validar_datos(datos),
        }

    def propietario(self, identificador, tipo="base"):
        registro = self.modelo.obtener(identificador, tipo)
        if not registro or str(registro.get("creado_por")) != str(self.usuario):
            raise PermissionError("Solo puedes modificar tus registros propios.")
        return registro

    def crear(self, codigo, descripcion, estado, fecha, datos):
        payload = self.validar_registro(codigo, descripcion, estado, fecha, datos)
        payload["creado_por"] = self.usuario
        return self.modelo.crear(payload)

    def editar(self, identificador, codigo, descripcion, estado, fecha, datos):
        self.propietario(identificador)
        payload = self.validar_registro(codigo, descripcion, estado, fecha, datos)
        return self.modelo.actualizar(identificador, self.usuario, payload)

    def eliminar(self, identificador, confirmado, tipo="base"):
        if not confirmado:
            raise ValueError("Confirma la eliminación.")
        self.propietario(identificador, tipo)
        return self.modelo.eliminar(identificador, self.usuario, tipo)

    def configurar(self, registro, parametro, valor, version, identificador=None):
        self.propietario(registro)
        if not str(parametro).strip() or int(version) < 1:
            raise ValueError("Parámetro obligatorio y versión mayor que cero.")
        payload = {f"m{self.modulo}_id": registro, "parametro": str(parametro).strip(),
                   "valor": str(valor), "version": int(version), "creado_por": self.usuario}
        if identificador:
            self.propietario(identificador, "config")
            return self.modelo.actualizar(identificador, self.usuario, payload, "config")
        return self.modelo.crear(payload, "config")

    def asignar(self, registro):
        self.propietario(registro)
        existentes = self.listar("rel")
        if any(str(r.get(f"m{self.modulo}_id")) == str(registro) and str(r.get("usuario_id")) == str(self.usuario) for r in existentes):
            raise ValueError("El registro ya está asignado a tu usuario.")
        return self.modelo.crear({
            f"m{self.modulo}_id": registro, "usuario_id": self.usuario,
            "fecha_asignacion": date.today().isoformat(), "estado": "Activo",
            "creado_por": self.usuario,
        }, "rel")

    def estado_asignacion(self, identificador, estado):
        self.propietario(identificador, "rel")
        if estado not in ESTADOS:
            raise ValueError("Estado no permitido.")
        return self.modelo.actualizar(identificador, self.usuario, {"estado": estado}, "rel")
