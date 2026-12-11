---
tipo: review
contrato: 1
pedido: v051
branch: melhoria/v051-erros-le-arquivados
commit: a9fd9420f6b3e06c5acc7cfdff77e20fd8586f65
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v051 (E2.3, PR 1404, E2.1)

## Parecer
Aprovado na revalidação (2.ª rodada). A 1.ª rodada (a4f832e1, parecer 8f6a02b3) reprovou pelo A1; esta lê só o delta 8f6a02b3..a9fd9420 (`forge-check parecer delta`: `revalida: sim`), dois arquivos, 3 linhas a mais e 2 a menos.

- delta lido: 77887712 alinha o M52 de tests/mutantes/v048-forge-erros-8.json à fonte (`de`: `chave = f"{FORA_DO_NOME.sub("?", pedido)}@`, `para`: `chave = f"{pedido}@`); a âncora existe uma vez em bin/forge_erros.py:83. a9fd9420 põe em bin/forge_erros.py:33 o comentário de que o arquivado só conta com o cabeçalho `## Histórico` (A2 da 1.ª rodada, atendido).
- A1 resolvido: o M52 aplicado à mão numa cópia do a9fd9420 (o `forge-mutante` foi recusado pela carga, load1/nproc 1.00 no teto 0.75) faz falhar `test_nome_do_pedido_com_controle_sai_saneado_na_chave` (FAILED, failures=1); sem a troca, `tests.test_forge_erros` passa (59 testes, OK). No CI, a parte 6/10 (ConferirTodas) ficou verde.
- TETO intacto: bin/forge_erros.py:20 segue `TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000`; nenhuma linha de `TETO` mudou contra o Base-sha 34899e71 (decisão do dono: o arquivamento entra sem subir o limite de leitura).
- mutantes M1 a M3 (tests/mutantes/v051.json): mortos na 1.ª rodada, no a4f832e1; o delta não toca as linhas deles.
- tamanho: 11 linhas de código no item mais 1 de comentário no delta, dentro do H1.
- ci: a9fd9420f6b3e06c5acc7cfdff77e20fd8586f65 verde
- run do CI: 48773384408, concluído com sucesso; suíte 1/10 a 10/10, instalação, verificações longas e teto de pulados verdes; faltava só `bateria (espera parecer)`, que espera este parecer.
