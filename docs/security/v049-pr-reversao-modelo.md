---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pr-reversao-modelo
commit: 4a131cb841532bb49ed307461413db167be8be91
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1331, cartão PR-REVERSAO-E-CANO, E1.1022)

Gatilhos: pipeline (`.github/`).

Escopo lido no head 4a131cb8 contra a base 545340c1: `.github/pull_request_template.md` (duas seções opcionais com comentário de uma linha), `tests/test_pull_request_modelo.py` (novo), `tests/test_forge_abrir_pr.py` (um teste) e o fragmento do changelog. `tests/catraca.py`, `templates/projeto/`, `tests/config.json` e `.github/workflows/` iguais à base (`git diff --quiet`, rc=0): nenhuma trava afrouxada nem nova, nenhum workflow, permissão ou ação tocada.

Superfície: o modelo é texto inerte que preenche o corpo do PR; o corpo é lido pela catraca do CI (script da base, não do PR) como dado. As seções novas são só comentários HTML e cabeçalhos, sem expressão `${{ }}`, sem comando e sem segredo; não abrem caminho de injeção no workflow nem mudam o que a catraca exige (o teste `test_catraca_nao_exige_as_secoes_novas` prova o corpo preenchido sem violação, com e sem as seções, e `test_catraca_segue_exigindo_as_obrigatorias` prova que as duas obrigatórias continuam barradas).

Testes do delta rodados localmente, um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_pull_request_modelo` (3 OK) e `CorpoPeloModelo.test_modelo_do_forge_sem_texto_nas_secoes_opcionais_abre_o_pr` (OK). Suíte inteira: CI do PR 1331 no head 4a131cb8 com 21 checks verdes (suíte 10/10, instalação, catraca), 5 pulados por regra de push na develop e só o check de espera do próprio parecer pendente.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Mudança de texto de modelo, sem caminho de ataque realista.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e os testes do delta; varreduras de segredo e de workflow não se aplicam ao delta (sem segredo, sem workflow alterado).
