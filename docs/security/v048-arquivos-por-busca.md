---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-arquivos-por-busca
commit: a34b6b4d4e13863b1a0472d87cdfc6f5d937cb0d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1088, E14.960)

- ci: a34b6b4d4e13863b1a0472d87cdfc6f5d937cb0d verde

Escopo: só o diff contra a `develop` (Base-sha 8ed2ca2a): `agents/tech-lead.md` (8 linhas reescritas), o fragmento `changelog.d/v048-arquivos-por-busca.md` e a classe `ArquivosDaTarefaPorBusca` em `tests/test_jarvis_nucleo.py`. A suíte inteira roda no CI (runs 46577961137 CI e 46577961087 Espera, ambos `success` no head); rodei localmente só a classe nova (1 teste, OK).

## Gatilhos
Gatilhos: texto de controle da fábrica (agente que guarda `R-MAIN`, `R-VERIFY`, `R-FLUXO`, `R-REVIEW`)

## Conferência
- Bloco "Regras que você guarda" (`agents/tech-lead.md:31`) intacto: os oito IDs seguem citados, sem mudança de linha.
- `R-MAIN`: a linha da versão (`agents/tech-lead.md:44`) mantém que só o usuário mescla na `main` e que o tech-lead para depois de abrir o PR `homolog` → `main`; o fechamento (`:35`) segue recusando a `main`; a descrição do frontmatter (`:3`) não mudou.
- `R-VERIFY`: nenhuma linha que trata de `--no-verify`, `--force` ou envio foi tocada (`:22` envio sem `-u` e `:31` inalterados).
- `R-REVIEW` e `R-FLUXO`: `:36` troca "você, que resolveu, não decide" por "você não decide"; o dever de revalidar de quem deu o parecer e o alcance decidido pelo `forge-check pr` ficam. `:21` (H1) só acrescenta uma frase; o teto, a exceção e a referência ao `tamanho-por-item.md` ficam. `:9`, `:12`, `:27`, `:45` e `:51` são só redação, sem perda de obrigação.
- Os 30 padrões de `invariantes` para `agents/tech-lead.md` em `tests/config.json` casam todos no head (conferido por regex).
- Sem segredo nem caminho novo no diff; changelog e teste não abrem superfície.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, regex dos invariantes, `gh pr checks 1088`, `gh run view`. Falta no ambiente: o varredor de segredos (fora do PATH; diff só de texto, sem impacto aqui).
