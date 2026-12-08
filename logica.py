import difflib
import json
import os
import unicodedata

# Estandariza el texto quitando mayúsculas, acentos, signos de puntuación y espacios extra
def normalizar_texto(texto):
    if not isinstance(texto, str):
        return ""
    texto = texto.lower().strip()
    
    texto = " ".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    for signo in (",", ".", "¿", "?", "¡", "!", "'", "’"):
        texto = texto.replace(signo, "")
    return " ".join(texto.split())

# Carga el diccionario desde ek archivo JSON, valida sus campos obligatorios y detecta duplicados
def cargar_datos(ruta="data/diccionario.json"):
    ruta_real = ruta
    if not os.path.exists(ruta_real):
        alternativa = "diccionario.json" if ruta != "diccionario.json" else "data/diccionario.json"
        if os.path.exists(alternativa):
            ruta_real = alternativa
        else:
            print(f"[AVISO] No se encontró el archivo de diccionario en '{ruta}'.")
            return []

    with open(ruta_real, "r", encoding="utf-8") as archivo:
        crudo = json.load(archivo)

    validos = []
    vistos_espanol = {}
    vistos_yaqui = {}

    for indice, entrada in enumerate(crudo, start=1):
        if not isinstance(entrada, dict):
            print(f"[AVISO JSON] Entrada #{indice} ignorada: no es un objeto válido.")
            continue

        llaves_faltantes = [k for k in ("yaqui", "espanol", "categoria") if k not in entrada or not str(entrada[k]).strip()]
        if llaves_faltantes:
            print(f"[AVISO JSON] Entrada #{indice} saltada por faltar llaves {llaves_faltantes}: {entrada}")
            continue

        esp_norm = normalizar_texto(entrada["espanol"])
        yaq_norm = normalizar_texto(entrada["yaqui"])

        if esp_norm in vistos_espanol:
            print(f"[DUPLICADO JSON] Español repetido en entrada #{indice}: '{entrada['espanol']}' (ya estaba en #{vistos_espanol[esp_norm]}).")
        else:
            vistos_espanol[esp_norm] = indice

        if yaq_norm in vistos_yaqui:
            print(f"[DUPLICADO JSON] Yaqui repetido en entrada #{indice}: '{entrada['yaqui']}' (ya estaba en #{vistos_yaqui[yaq_norm]}).")
        else:
            vistos_yaqui[yaq_norm] = indice

        validos.append(entrada)

    return validos

# Busca una coincidencia exacta en el idioma de origen y devuelve su traducción al idioma destino.
def traducir(diccionario, texto, de="espanol", a="yaqui"):
    limpio = normalizar_texto(texto)
    if not limpio:
        return None

    for entrada in diccionario:
        if normalizar_texto(entrada.get(de, "")) == limpio:
            return entrada.get(a, "")
    return None

# Busca coincidencias parciales en ambos idiomas o sugiere palabras similares si no hay resultados.
def buscar_palabra(diccionario, texto):
    limpio = normalizar_texto(texto)
    if not limpio:
        return {"encontrado": False, "resultados": [], "sugerencias": []}

    resultados = [
        entrada for entrada in diccionario
        if limpio in normalizar_texto(entrada["espanol"])
        or limpio in normalizar_texto(entrada["yaqui"])
    ]

    if resultados:
        return {"encontrado": True, "resultados": resultados, "sugerencias": []}

    vocabulario = [entrada["espanol"] for entrada in diccionario] + [entrada["yaqui"] for entrada in diccionario]
    mapa_normalizado = {normalizar_texto(palabra): palabra for palabra in vocabulario}
    coincidencias = difflib.get_close_matches(limpio, mapa_normalizado.keys(), n=3, cutoff=0.6)
    sugerencias = [mapa_normalizado[c] for c in coincidencias]

    return {"encontrado": False, "resultados": [], "sugerencias": sugerencias}

# Obtiene y devuelve una lista ordenada alfabéticamente con todas las categorías únicas del diccionario.
def listar_categorias(diccionario):
    categorias = {entrada["categoria"].strip() for entrada in diccionario if entrada.get("categoria")}
    return sorted(categorias)


def filtrar_por_categoria(diccionario, categoria):
    if not categoria or categoria == "Todas":
        return list(diccionario)
    return [entrada for entrada in diccionario if entrada["categoria"].strip() == categoria.strip()]


if __name__ == "__main__":
    datos_prueba = cargar_datos("data/diccionario.json")
    print(f"Entradas cargadas: {len(datos_prueba)}")
    print("Español -> Yaqui ('hola'):", traducir(datos_prueba, "hola"))
    print("Yaqui -> Español ('Lios em chania'):", traducir(datos_prueba, "Lios em chania", "yaqui", "espanol"))