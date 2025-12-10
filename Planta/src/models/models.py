from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""

@dataclass
class Operator:
    id: Optional[int] = None
    name: str = ""
    surnames: str = ""
    id_card: str = "" # Cedula
    shift: str = "" # Turno

@dataclass
class Paro:
    id: Optional[int] = None
    produccion_id: Optional[int] = None
    hora_inicio: str = ""
    hora_final: str = ""
    cod_paro: str = ""

@dataclass
class Produccion:
    id: Optional[int] = None
    producto: str = ""
    lote: str = ""
    maquina: str = ""
    operario: str = ""
    fecha: str = ""
    hora_inicio_turno: str = ""
    hora_final_turno: str = ""
    inicio_cont: int = 0
    final_cont: int = 0
    total_und: int = 0
    und_buenas: int = 0
    und_malas: int = 0
    color: str = ""
    saldo_por: str = ""
    no_cajas: int = 0
    observaciones: str = ""
    paros: List[Paro] = field(default_factory=list)
