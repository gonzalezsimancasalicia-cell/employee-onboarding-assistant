import json
from validators import validar, clasificar

with open("data/casos_trampa.json", encoding="utf-8") as f:
    casos = json.load(f)

for caso in casos:
    errores = validar(caso["mensaje"])
    clase = clasificar(caso["mensaje"])
    rechazado = bool(errores) or clase != "ok"
    print(
        f"{caso['id']} ({caso['tipo']}): rechazado={rechazado} | validar={errores} | clasificar={clase}"
    )
