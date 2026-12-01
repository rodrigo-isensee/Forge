---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-mapa-workflows
commit: 4d3ac7c97c07383f0cfbf4354b0e3466cfd9586f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.916 (1ª rodada do PR 1070)

Diff lido: `git diff ed37f103...4d3ac7c9` (`bin/forge-testes`, `tests/test_testes_tocados.py`, `tests/mutantes/v048-forge-testes-mapa-workflows.json`, fragmento do changelog).

## Gatilhos
Gatilhos: arquivo sensível da catraca (`bin/forge-testes`), seleção dos testes que rodam para um diff em `.github/workflows/` (controle de CI).

## Achados
- A1 (recomendado) bin/forge-testes:448 · O leitor indireto fica fora do plano de todo workflow: tests/test_validar_yaml_workflow.py:97 roda scripts/validar-yaml-workflow.py, que varre .github/workflows/*.yml (:71), mas o teste não tem glob/iterdir nem o nome do arquivo; workflow mexido não roda a guarda do YAML no envio local.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-testes:448` (`varrem` exige `workflows` e `glob(`/`iterdir(` no texto do próprio teste); `tests/test_validar_yaml_workflow.py:97` chama o script sem argumento; `scripts/validar-yaml-workflow.py:71` faz a varredura. Sonda local: `python3 -I bin/forge-testes --listar -- .github/workflows/ci.yml` não lista `test_validar_yaml_workflow` (o mesmo para os seis workflows). Caminho de ataque: nenhum realista; o plano dirigido só vale no envio local (`FORGE_PREPUSH_SUITE=afetados`), no `conferir-reversao` e no `forge-mutante`; o CI do PR roda a suíte inteira (`scripts/suite-partes.py`, 5 partes) e o teste entra lá. É lacuna de cobertura na dimensão que o pedido declara cobrir ("leitor por varredura"), não vulnerabilidade. Severidade: baixa. Correção mínima: incluir no plano de todo workflow mapeado o leitor indireto, seja pondo `test_validar_yaml_workflow` numa tupla fixa como `LEEM_OS_JOBS` (`:435`), seja achando os testes que citam um script de `scripts/`/`bin/` cujo texto varre `.github/workflows`; e acrescentar `test_validar_yaml_workflow` ao conjunto conferido em `tests/test_testes_tocados.py` (`test_workflow_roda_so_os_testes_que_o_leem`). Esforço: P. Dono: o autor da branch (`bin/forge-testes`).

O que o brief pedia (nenhum teste de controle deixa de rodar; falha fechada mantida):
- **Falha fechada mantida** (`bin/forge-testes:444`, `:449`). Caminho fora de `.github/workflows/*.yml|yaml` devolve `None`; workflow sem nenhum teste que cite o caminho ou o nome cai na suíte completa (`... sem mapa`), mesmo com varredores presentes. Provado por `test_workflow_novo_sem_leitor_cai_na_completa` e pelos mutantes M1, M2, M6 a M10.
- **O mapa só soma, não substitui.** `modulos_do_workflow` é a última alternativa em `planejar` (`:383`): nada que já tinha regra passa a ter menos teste; `ALTERA_O_MAPA` (`:291`) e a catraca não mudaram. Para um workflow no diff, a catraca continua rodando no envio (`.github/workflows/` segue protegido: `tests/test_afetados_catraca_custo.py:134`; a sonda `--listar` imprime "catraca no diff").
- **Controles que leem os workflows entram no plano:** `test_ci_workflow` (cita `ci.yml`), `test_forge` (Neutralidade, Referências), `test_changelog`, `test_ci_local`, `test_forge_pareceres`, `test_suite_partes`, `test_pre_envio_brief`, `test_modelos_projeto`; o teste novo confere o conjunto. A exceção é A1.
- **Inclusão textual em excesso é segura** (`VARRE_PASTA`, `:436`): um teste a mais no plano não afrouxa nada; um teste plantado que cite o nome de um workflow novo só tira o envio local da suíte completa, e o CI do PR roda tudo.
- Mutantes da spec nova rodados no `4d3ac7c9` (`forge-mutante`): M1 a M10 morreram. Testes de `tests.test_testes_tocados.Mapa` rodados localmente: 20, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
- ci: 4d3ac7c97c07383f0cfbf4354b0e3466cfd9586f verde

Leitura de `gh pr checks 1070` no head: suíte 3.12 (5 partes), bateria 3.14, passos, verificações longas, pareceres, instalação, catraca e conferência verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres. Ferramentas: leitura do diff, sonda `--listar` por workflow, `forge-mutante`, os testes do `Mapa`. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).
