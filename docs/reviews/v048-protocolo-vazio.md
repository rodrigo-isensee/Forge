---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: d894238a451f6a43304117b662fabe7683cf7a29
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 995, volta 1 até d894238a, E14.282)

Escopo: só o delta `7e09b1b8..d894238a`, lido por `forge-check parecer delta docs/reviews/v048-protocolo-vazio.md` (no domínio: `hooks/conformidade.py`, `tests/test_conformidade_pareceres.py`, `tests/mutantes/v048-protocolo-vazio.json`, `tests/mutantes/v0481-f1p2-c1b2-4.json`, `docs/hooks.md`, `changelog.d/v048-protocolo-vazio.md`). Fora do delta, nada relido.

- ci: d894238a451f6a43304117b662fabe7683cf7a29 verde

CI do head revisado: run 46246762767, todos os jobs concluídos em sucesso ou pulados por evento.

## Delta lido
- `hooks/conformidade.py:316`: `SEM_PROTOCOLO = {"GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"}`. O `git()` de `hooks/_comum.py:285` só filtra as `GIT_*` herdadas e soma o `ambiente` depois, então a variável chega ao `cat-file` de `lista_fechada` (linha 2807) e o PATH segue herdado (o `!touch` do teste roda de fato sem a correção). Comentário e docstring dizem o mecanismo real. Fecha o meu A1 (e o A6 do #944 pelo mesmo caminho).
- `tests/test_conformidade_pareceres.py:540`: teste novo `test_alias_do_helper_nao_roda_no_clone_parcial`, clone parcial com ref para objeto ausente, `alias.remote-<nome>` na config da cópia, nenhum helper no PATH, subtestes `vcs=""` e `vcs=none`; teste de comportamento do ramo de falha (marca ausente), não lê a fonte. Docstrings dos testes S9 e S11 alinhadas.
- Mutantes: `C1B2-PROTOCOLO-VAZIO-M1` agora remove o `GIT_NO_LAZY_FETCH` (uma linha de guarda, um mutante); texto do `C1B2-M32` alinhado.
- `docs/hooks.md:77` e `changelog.d/v048-protocolo-vazio.md:2` descrevem a busca preguiçosa desligada como o que fecha e a lista do ambiente como segunda camada, com o antecedente certo: fecham meus A2 e A3.

Rodado aqui (não a suíte): os 3 testes de clone parcial (alias do helper, transporte chamado none, transporte de nome livre): 3 testes, OK; `bin/forge-mutante --processos 1 tests/mutantes/v048-protocolo-vazio.json`: `C1B2-PROTOCOLO-VAZIO-M1 · morreu · hooks/conformidade.py:316`; `--ids C1B2-M32 tests/mutantes/v0481-f1p2-c1b2-4.json`: `morreu · hooks/conformidade.py:2808` (git 2.43).

Fora deste item, como o brief diz: a segunda camada para git sem `GIT_NO_LAZY_FETCH` (cartão se a segurança pedir; o parecer dela no `08514cac` aprova sem pedi-la).

## Parecer
Aprovado. A correção é a mínima pedida na 1ª rodada, o teste novo cobre a família do alias sem PATH e mata o mutante declarado, e os textos dizem o mecanismo real. Checklist de leitura (`docs/engineering/praticas.md`) no que o delta alcança: escopo respeitado; commit único com mensagem clara; tamanho muito abaixo do teto (H1).
