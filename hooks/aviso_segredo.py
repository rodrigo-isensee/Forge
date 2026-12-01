#!/usr/bin/env python3
"""Forge: aviso_segredo (BP10-HIGIENE-SEGREDO, item 21; v048 E14.835) - avisa quando a mensagem traz um segredo colado.

UserPromptSubmit: procura na mensagem, nos primeiros TETO_DA_LEITURA caracteres, os PADROES de chave conhecidos, todos por
prefixo fixo e tamanho (nunca hexa solto: hash de commit, sha256 e uuid não avisam). Achou: uma linha ao USUÁRIO
(`systemMessage`, com o tipo da chave e nunca o valor; nunca `additionalContext` nem `decision`: ADR 0003, item 1) e
saída 0. Nunca bloqueia: a chave já está na conversa, e o aviso é para trocá-la. Nada grava, sem rede. Fora de projeto do
Forge e do clone do Forge: silêncio. Erro interno: silêncio e uma linha no erros.log (o `executar`) só com o tipo do
erro, nunca a mensagem dele (que poderia trazer o valor). Só biblioteca padrão."""
import json
import re

from _comum import executar

TETO_DA_LEITURA = 100_000  # caracteres do início da mensagem: o tempo não cresce com ela
PADROES = (  # (tipo, forma): prefixo fixo de emissor, sem termo de projeto (R-NEUTRO)
    ("token do GitHub", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("token do GitLab", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}")),
    ("chave de acesso da AWS", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("chave de API do Google", re.compile(r"\bAIza[A-Za-z0-9_-]{35}")),
    ("token do Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("chave de API (sk-)", re.compile(r"(?<![\w-])sk-(?:[A-Za-z0-9]+-)*[A-Za-z0-9_-]{20,}")),
    ("chave privada", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
)
AVISO = ("Forge aviso_segredo: a mensagem parece trazer {tipos} (valor não repetido); revogue a chave e gere outra, "
         "nunca em arquivo nem commit. Só aviso.")


def achados(texto):
    """Os tipos de chave achados no início do texto, na ordem de PADROES, sem repetir."""
    trecho = texto[:TETO_DA_LEITURA]
    return [tipo for tipo, forma in PADROES if forma.search(trecho)]


def principal(hook):
    prompt = hook.campo("prompt")
    if hook.campo("hook_event_name") != "UserPromptSubmit" or not isinstance(prompt, str):
        return
    if hook.projeto(hook.cwd(), clone_do_forge=True) is None:
        return
    try:
        tipos = achados(prompt)
    except Exception as erro:  # noqa: BLE001 - o erros.log leva só o tipo do erro, nunca o texto da mensagem
        raise RuntimeError(f"achados: {type(erro).__name__}") from None
    if tipos:
        print(json.dumps({"systemMessage": AVISO.format(tipos=", ".join(tipos))}, ensure_ascii=False))


if __name__ == "__main__":
    executar("aviso_segredo", principal)
