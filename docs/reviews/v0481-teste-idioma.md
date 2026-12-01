---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v0481-teste-idioma
commit: 1d8ab18625f91b5d44c6b913686cc4d20ff6c2d6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v0481-teste-idioma (PR 1069, E14.813)

- ci: 1d8ab18625f91b5d44c6b913686cc4d20ff6c2d6 verde
- CI lido em `gh pr checks 1069`: suíte 1/5 a 5/5, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada e catraca (conferência) em pass; fora `bateria (pareceres)`, `bateria` e `catraca`.
- Diff contra a develop (f5c014d9): `tests/test_pre_push_trava.py` (+3, só teste) e `changelog.d/v0481-teste-idioma.md`; 0 linhas de código de produção (H1 folgado), nenhuma guarda mudada, sem mutante a declarar.

## Achados
- A1 (recomendado) tests/test_pre_push_trava.py:28 · Mecanismo duplicado: a develop já tira o aviso setlocale na medida (AVISO_DE_LOCALE, :633, E14.75). Reproduzido: sem a linha 28 e com LC_ALL=en_US.UTF-8 ausente, 55 testes OK (4 pulados); com o idioma fixo o filtro vira no-op. Manter um só.
- A2 (recomendado) tests/test_pre_push_trava.py:26 · "idioma que toda máquina tem" não vale fora da glibc recente (o macOS não traz C.UTF-8): lá a linha 28 cria o aviso que diz evitar e só o filtro da :633 o salva. Ajustar o comentário ou usar LC_ALL=C.

## Sondas

## Parecer
Aprovado. Faz o que a E14.799 pede (o teste da trava roda com idioma fixo e passa: 55 testes, 4 pulados pelo sandbox, no head 1d8ab186, local e no CI), sem tocar o hook nem `tests/config.json` (R-NEUTRO; catraca sem afrouxamento). Leitura do checklist: itens 1, 2, 3, 7 e 9 sem bloqueio; commits limpos (test e merge da develop sem conflito, R-FLUXO).

A situação descrita no PR ("o teste cai") não se reproduz mais na base: a E14.75 (#980) já ancorou o filtro do aviso no ponto onde se mede o texto da trava. A mudança é endurecimento redundante, não correção; A1 e A2 viram cartão depois do merge (R-REVIEW), sem devolver.

Mutante rodado à mão: cópia do head sem a linha 28, com `LC_ALL=en_US.UTF-8` (aviso do bash confirmado em `bash -c`): `Ran 55 tests ... OK (skipped=4)`; o mutante sobrevive, o que prova A1. Não é guarda, então não exige teste de ramo de falha.
