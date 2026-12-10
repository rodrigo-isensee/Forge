---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rc1
commit: af149c6c27745e31f2e5092dfe12a80e92ce63a6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 pesos do --conferir (#1276, PESOS-CONFERIR-RC0-COM-PESOS-ERRADOS, E1.690)

1.ª rodada sobre af149c6c (base 6783ca1b): `scripts/pesos-do-ci.py` (+25/-4), `tests/test_pesos_do_ci.py` (+45/-1), `tests/mutantes/v049-pesos-conferir-rc1.json` (M1 a M6), fragmento `changelog.d/v049-pesos-conferir-rc1.md`. Um commit para o item E1.687; código bem abaixo do teto H1.

- ci: af149c6c27745e31f2e5092dfe12a80e92ce63a6 verde
- checks lidos: `gh pr checks 1276`, as 10 partes da suíte, instalação, passos, verificações longas, catraca (conferência) e árvore provada em pass; só `bateria (espera parecer)` pendente, que espera este parecer
- ferramenta: `bin/forge-mutante tests/mutantes/v049-pesos-conferir-rc1.json` em af149c6c: M1 a M6 morreram (linhas 107, 107, 109, 253, 255, 257).
- testes afetados: `python3 -m unittest tests.test_pesos_do_ci tests.test_ci_rapido_guardas`: 53 OK.

## O que foi lido
- `pesos_fora_do_medido` (scripts/pesos-do-ci.py:101): percorre só as unidades medidas; peso não numérico (inclusive `bool`, pelo `type()` exato) fica para `pesos_velhos`; acusa quando a diferença absoluta passa de `PISO_S` (2 s) e a razão passa de `FATOR_TOLERADO` (2), nos dois sentidos (max/min). Medido 0.0 com peso de 5 s acusa, o que está certo. Uma linha por unidade, em ordem.
- `--conferir` lê a API pelo mesmo `coletar` da geração (mesmas guardas de execução, PR, perna e anotação, A2 do #576 e A1 do v048), e o `juntar` dá o medido como na geração: o conferido é exatamente o que a regeração gravaria.
- O leitor é montado uma vez em `main` (`ler = ler or leitor_da_api(env)`, :249), antes do ramo, e serve aos dois caminhos (M59 e M60 de v047-ci-rapido-5 seguem valendo; montar o leitor não abre rede).
- Sem amostra (API sem execução válida), avisa em stderr e confere só as chaves, como a docstring diz.

## Mudança de comportamento: sem rede, rc 1
Reproduzido: com `GITHUB_API_URL=http://127.0.0.1:9`, o head sai `rc=1` com `erro ao ler a API (URLError)`; o script da base, no mesmo ambiente, sai `rc=0`. Quem chama o `--conferir`: busca em `.github/`, `bin/`, `scripts/`, `hooks/`, `.githooks/`, `skills/`, `agents/` e `tests/` acha só o passo manual da marca de versão (`skills/trabalho-em-paralelo/ritmo-e-corte.md:53`, dono o tech-lead), que já precisa de rede e token para regerar os pesos na mesma marca; nenhum workflow, hook, pre-push ou teste de subprocesso o chama. Não quebra uso de CI; o uso local offline deixa de existir, e falhar fechado sem a medida é o certo para um conferidor.

## Valores esperados trocados
Nenhum. O único teste anterior tocado, `test_conferir_sai_1_com_pesos_velhos_e_0_com_pesos_em_dia`, mantém os rcs 0 e 1 e só ganha `ler=FalsaApi([], {}, {})` (sem isso iria à rede). `test_conferir_com_pesos_que_nao_sao_objeto_sai_1` não mudou e segue sem rede (lista não chega ao `coletar`).

## Achados
- A1 (recomendado) skills/trabalho-em-paralelo/ritmo-e-corte.md:53 · o passo da marca diz que `--conferir` acusa pesos velhos, mas não que agora exige rede e `GH_TOKEN` (anônimo, as centenas de chamadas passam do limite de 60/h e dá rc 1); citar o token no comando.
- A2 (recomendado) scripts/pesos-do-ci.py:254 · com a API fora, o rc 1 só diz `erro ao ler a API` e some com os motivos de chave já achados por `pesos_velhos`; imprimir os motivos antes de ir à API.

## Parecer
Aprovado. Faz o que E1.687 pede, sem mais: o `--conferir` passa a sair 1 com peso fora do medido por fator 2 e 2 s, com teste nos dois sentidos, na tolerância (dentro do fator, abaixo do piso, igual) e no peso não numérico; uma guarda, um mutante, todos mortos. A mudança de rc offline não alcança CI nem hook (`R-FLUXO`, `R-CUSTO`: só leitura da API, sem serviço pago). Os dois achados são de texto e diagnóstico e não devolvem (`R-REVIEW`).
