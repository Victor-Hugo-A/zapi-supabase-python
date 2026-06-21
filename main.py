import os
import re

import requests
from dotenv import load_dotenv
from supabase import create_client


load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

ZAPI_INSTANCE_ID = os.getenv("ZAPI_INSTANCE_ID")
ZAPI_TOKEN = os.getenv("ZAPI_TOKEN")
ZAPI_CLIENT_TOKEN = os.getenv("ZAPI_CLIENT_TOKEN")


def validar_variaveis():
    variaveis_obrigatorias = {
        "SUPABASE_URL": SUPABASE_URL,
        "SUPABASE_KEY": SUPABASE_KEY,
        "ZAPI_INSTANCE_ID": ZAPI_INSTANCE_ID,
        "ZAPI_TOKEN": ZAPI_TOKEN,
        "ZAPI_CLIENT_TOKEN": ZAPI_CLIENT_TOKEN,
    }

    faltando = [nome for nome, valor in variaveis_obrigatorias.items() if not valor]

    if faltando:
        raise RuntimeError(
            "Configure as variaveis no arquivo .env: " + ", ".join(faltando)
        )


def apenas_numeros(valor):
    return re.sub(r"\D", "", valor or "")


def buscar_contatos():
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    response = (
        supabase.table("contatos")
        .select("nome_contato, telefone")
        .eq("ativo", True)
        .limit(3)
        .execute()
    )

    return response.data


def enviar_mensagem(nome_contato, telefone):
    url = (
        f"https://api.z-api.io/instances/{ZAPI_INSTANCE_ID}"
        f"/token/{ZAPI_TOKEN}/send-text"
    )

    mensagem = f"Olá, {nome_contato} tudo bem com você?"

    payload = {
        "phone": apenas_numeros(telefone),
        "message": mensagem,
    }

    headers = {
        "Client-Token": ZAPI_CLIENT_TOKEN,
        "Content-Type": "application/json",
    }

    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()

    print(f"Mensagem enviada para {nome_contato}: {response.json()}")


def main():
    validar_variaveis()

    contatos = buscar_contatos()

    if not contatos:
        print("Nenhum contato ativo encontrado.")
        return

    for contato in contatos:
        enviar_mensagem(contato["nome_contato"], contato["telefone"])


if __name__ == "__main__":
    main()
