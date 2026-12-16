---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2554, volta 5)

Revalidação (H3) do review de 3170880 no head 6af0842, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 3170880d..6af08427, domínio código e testes): `bin/forge-check`, `tests/mutantes/v049-selar-repositorio-5.json`, `tests/test_selo_repositorio.py` (commits c83462cc e 6af08427; f01a2c78, 906484d3 e 0368a74f são pareceres).

## Parecer
Reprovado, só pelo CI vermelho no Revisar-sha (A3). A correção do código está certa:
- `copia_fora_do_sha` (`bin/forge-check:12365`) exige `fullmatch` de cada linha com `COPIA_NO_CODIGO` contra `molde_da_copia_do_parecer`, montado da própria `linha_da_copia_local` com a branch, o papel e o Revisar-sha do cabeçalho. Fonte única da forma, sem lista de grafias. A cópia é o único trecho livre (o mesmo caminho nas duas ocorrências, por retrorreferência), e o `git -C` é literal quando há `Repositório:`.
- Testes novos S10, S11, S12, sufixo apagado, texto a mais no fim e `git -C` diferente: reprovam. Os legítimos (brief gerado sem edição, `test_s2_a_branch_que_anda_leva_o_corpo_junto`) seguem passando, assim como S1, S2 e S7 a S9 e os testes do A2 e do A5. Rodei `bin/forge-testes tests/test_selo_repositorio.py`: 43 casos, OK.
- Mutantes de `tests/mutantes/v049-selar-repositorio-5.json` sobre `bin/forge-check:12365` (guarda desligada; `fullmatch` trocado por `search`) e `:12378` (`git -C` livre): a job `mutação (specs do diff)` do `-5.json` passou no run 49820807291. Aqui o `bin/forge-mutante --ids` não rodou por causa da carga da máquina (semáforo saiu com 3).
- Cerca de 20 linhas de código no delta, dentro do H1. Os commits seguem Conventional Commits.

O A7 da segurança (metacaractere de shell no trecho livre da cópia, S13 e S14) fica com a segurança (`R-SEGURANCA`). Não refaço essa análise aqui.

- ci: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8 vermelho
Run `CI` 49820807291: `suíte (python 3.12, parte 6/10)` em fail com `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` (acusa dois mutantes do `-4.json`); `mutação (specs do diff) (tests/mutantes/v049-selar-repositorio-4.json)` e `bateria` também em fail.

## Achados
- A3 (bloqueante) bin/forge-check:12365 · a guarda trocada deixou órfãos os mutantes de tests/mutantes/v049-selar-repositorio-4.json:26 e :36 (`de` com a linha removida); suíte 6/10 e mutação do -4.json vermelhas no CI. Apagá-los ou apontá-los para :12365.
