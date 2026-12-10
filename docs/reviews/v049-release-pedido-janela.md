---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-pedido-janela
commit: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1166, PR 1361, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 4)

Diff 572c8ee3..d0ca7cf8, classe C: `scripts/abrir-pedido-release.py`, `bin/forge-testes`, `tests/test_reval_delta.py` (E1.1165), `tests/test_abrir_pedido_janela.py`, `tests/mutantes/v049-release-pedido-janela.json`, `changelog.d/v049-release-pedido-janela.md`. Primeira rodada.

## Achados
- A1 (recomendado) scripts/abrir-pedido-release.py:91 · carga do forge_erros sem try: módulo ausente sai por traceback com rc 1, o mesmo código de "o pedido já existe" (sonda: script copiado sem bin/, rc=1, FileNotFoundError, nada gravado); captar e virar `janela não lida` ou Recusa (rc 2), como o promover-homolog.py:194

## Parecer
Aprovado. Faz o que a fatia pede, nem mais: `janela_da_retro` só lê pelo `forge_erros.anterior` e `forge_erros.retro` (sem duplicar a regra da janela), o motivo (str) vira `janela não lida`, sem retro anterior pede o início, e o pedido abre igual (rc 0). O texto vindo da retro não entra no pedido: só o nome derivado da versão já validada e a data formatada; `MODELO.format` não reinterpreta o valor de `janela`, sem injeção de chave nem de linha. `pasta.parent.parent` como raiz é coerente com a docstring; `--pedidos` fora de `docs/pedidos` só cai em "sem retro anterior". A janela é calculada antes do `O_EXCL` também quando o pedido já existe: custo desprezível, sem efeito.

- Tamanho (H1): 25 linhas de código (script e mapa), um comportamento.
- Mapa do `bin/forge-testes`: `test_abrir_pedido_janela` nas duas entradas certas (o script e o `forge_erros.py` de que ele passa a depender).
- `tests/test_reval_delta.py` (E1.1165): contagens conferidas no diff; script 1 → 3 (docstring, janela da E2.5 e a já existente) e teste novo 2, todas `prosa`; o script não abre `docs/retrospectivas/`, quem lê é o `forge_erros`.
- Testes: ambiente limpo e `python3 -I` (AR-4, AR-5); datas fixas, o fim 2026-12-08 22:30 já passou e o 2999 cobre o "fim no futuro" sem depender do relógio além disso.
- Spec dos mutantes alinhada às linhas do head (AR-12): o log do autor no d0ca7cf8 dá RPJ-M1 :101, M2 :100, M3 :96, M4 :99.
- Fora do brief (`arquivos:`): `bin/forge-testes` e `tests/test_reval_delta.py`, justificados no PR (mapa exigido pelo `MapaCobreOQueOsTestesLeem`; C-2 do CI parte 4/10).

Verificação própria:
- `python3 -m unittest tests.test_abrir_pedido_janela tests.test_abrir_pedido_release`: 16 testes, OK.
- `bin/forge-mutante --cobertura --base 572c8ee3`: rc 0 (guardas :96 e :99 cobertas por RPJ-M3 e RPJ-M4).
- `bin/forge-mutante tests/mutantes/v049-release-pedido-janela.json --processos 1`: recusado pela carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"), rc 2. Li cada mutante do log do autor (`head=d0ca7cf8…`, os 4 `morreu`, rc=0) contra o teste:
  - RPJ-M1 (`inicio` no lugar de `fim`): a E2.5 diria `desde 2026-12-08 09:20`; `test_ataque_1` exige `desde 2026-12-08 22:30` e recusa `09:20`. Morre.
  - RPJ-M2 (`raise Recusa(retro)`): rc 2; `linha_e25` exige rc 0 em `test_ataque_2` e `test_ataque_4`. Morre.
  - RPJ-M3 (`if False` no `anterior is None`): `retro(raiz, None)` devolve "versão None fora da forma", a linha vira `janela não lida`; `test_ataque_3` exige `sem retro anterior`. Morre.
  - RPJ-M4 (`if False` no `isinstance`): `retro['fim']` sobre str levanta TypeError, rc 1; `test_ataque_2` exige rc 0. Morre.

CI lido em `gh pr checks 1361` no head: todos `pass`, fora `bateria (espera parecer)`, pendente à espera deste parecer; os `skipping` são os jobs de push na develop.

- ci: d0ca7cf8e6a91ccf4bed7b26075897de9db3a736 verde

Segurança e QA têm parecer próprio no mesmo head (`R-SEGURANCA`, `R-QA`); não refeitos aqui.
