import json
from pathlib import Path
import unicodedata
import difflib

def cargar_datos(nombre_archivo):
    with open(Path(__file__).parent /"data" / nombre_archivo, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    return datos

def normalizar_texto(texto):
    texto = texto.replace("’", "'")  
    texto = texto.replace("‘", "'")
    texto = texto.replace("?", "")   
    texto = texto.replace("¡", "")
    texto = texto.replace("!", "")
    texto = texto.replace(".", "")

    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ASCII", "ignore").decode("utf-8")
    return texto.lower().strip()

def buscar_traduccion(diccionario, texto_usuario):
    limpiar_texto_usuario = normalizar_texto(texto_usuario)
    resultados = []

    for entrada in diccionario:
        if limpiar_texto_usuario == normalizar_texto(entrada.get("yaqui")):
            resultados.append(entrada)
        elif limpiar_texto_usuario == normalizar_texto(entrada.get("espanol")):
            resultados.append(entrada)
    return resultados

def buscar_sugerencias(diccionario, texto_usuario, n=3, cutoff=0.6):
    limpiar_texto_usuario = normalizar_texto(texto_usuario)
    mapa = {}

    for entrada in diccionario:
        mapa[normalizar_texto(entrada.get("yaqui"))] = entrada.get("yaqui")
        mapa[normalizar_texto(entrada.get("espanol"))] = entrada.get("espanol")

    parecidas = difflib.get_close_matches(limpiar_texto_usuario, mapa.keys(), n=n, cutoff=cutoff)
    return [mapa[palabra] for palabra in parecidas]

def buscar_palabra(diccionario, texto_usuario):
    resultados = buscar_traduccion(diccionario, texto_usuario)

    if resultados:
        return {"encontrado": True, "resultados": resultados, "sugerencias": []}
    else:
        sugerencias = buscar_sugerencias(diccionario, texto_usuario)
        return {"encontrado": False, "resultados": [], "sugerencias": sugerencias}

def listar_categorias(diccionario):
    categorias = set()
    
    for entrada in diccionario:
        categorias.add(entrada.get("categoria", "Sin categoría"))
    return sorted(categorias)

def filtrar_por_categoria(diccionario, categoria):
    filtradas = [entrada for entrada in diccionario if entrada.get("categoria") == categoria]
    return filtradas


if __name__ == "__main__":
    datos = cargar_datos("diccionario.json")
    print(listar_categorias(datos))
    print(filtrar_por_categoria(datos, "Naturaleza"))
    print(buscar_palabra(datos, "jewii"))