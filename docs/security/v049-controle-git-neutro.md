---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: 7b2a250a44e6e071446084dbaa44ad467c0ec91c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1731, leitura do git no controle, no decisor e no reuso da suíte, E1.3925)

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_controle.py`, `bin/forge_decisor.py`, `bin/forge-testes`, `scripts/suite-paralela.py`).

## Conclusão
Reprovado por um bloqueante, de correção pequena: a linha nova do mapa de testes quebra um teste que já existia, e a suíte do CI está vermelha por isso. Li o delta desde o parecer dado sobre `1e603c0`. Os dois achados anteriores fecharam, e o código das leituras está certo.

**As leituras das três ferramentas ficaram no caminho protegido?** Sim. O delta não muda nenhuma delas: controle, decisor e reuso da suíte leem por `git_neutro` (`bin/forge_controle.py:48`), e falha de leitura sai como código 1, sem recuo.

**As isenções têm motivo verdadeiro?** Sim, as duas, que o delta não toca. A condição passou para o `git()` do `bin/forge-check`, e a spec `v0480-d5-filtro-decisao-4.json`, que a prova ali, está verde no CI.

**afrouxamento real: não.** O delta troca o modo de carregar um módulo, volta a salvar a remoção de submódulo, como na base, e acrescenta um teste ao mapa. Nenhuma regra, recusa ou limiar sai.

## Achados
- A1 (bloqueante) bin/forge-testes:232 · a linha nova soma `test_controle_git_neutro` aos seis módulos, e `tests/test_testes_tocados.py:142` exige para cinco deles o plano exato do `FORGE_CHECK`: o teste falha nos cinco e deixa vermelha a parte 1/10 da suíte no CI

## Sondas
- S1 · tests.test_testes_tocados.Mapa.test_modulos_do_forge_check_rodam_os_testes_dele, na minha cópia e no CI (run 51616132932) · espera: verde · obtido: 5 falhas, com `test_controle_git_neutro` a mais no plano

## Detalhe dos achados
**A1.** Sem caminho de ataque: o mapa ficou mais largo, não mais estreito. É bloqueante por ser defeito provado, com check obrigatório vermelho. Severidade: baixa. Correção mínima: dar ao `forge_decisor`, o único dos seis que o delta mudou, uma linha própria no mapa com o teste a mais, e separar o caso dele no teste, com o plano exato que ele passa a ter; os outros cinco voltam à linha de antes. Esforço P. Dono: `tech-lead`.

## Achados anteriores
**A1 anterior (carga do módulo vizinho): fechado.** `bin/forge_decisor.py:57` carrega o `forge_controle.py` pelo caminho do arquivo e não mexe mais na busca de módulos. Prova: `test_decisor_carrega_o_controle_vizinho_com_outra_pasta_antes_na_busca`. A spec `v0480-d5-filtro-decisao.json`, que estava vermelha, está verde no CI.

**A2 do review (submódulo de pasta apagada): fechado.** `bin/forge_controle.py:59` conta a pasta apagada como vazia, e o salvamento grava a remoção. Prova: `test_salvar_grava_a_remocao_do_submodulo_de_pasta_apagada`.

**Os dois `except` unidos em `_pasta_vazia`:** nenhum erro de leitura passou a valer como "vazia". Simulei os 131 códigos de erro do sistema, e só o de caminho inexistente (`ENOENT`) dá "vazia"; sem permissão, falha de disco e arquivo no lugar da pasta seguem como não conferidos. Em repositório de brinquedo:
- link quebrado no lugar do submódulo: `recusado`;
- link para pasta cheia, ou pasta só com arquivo oculto: `nao-verificavel`;
- pasta apagada, com a config mandando ignorar submódulos: a remoção continua à vista e é salva.

## Provas executadas
- `tests.test_controle_git_neutro`, `tests.test_decisor` e `tests.test_forge_controle` na minha cópia: 97 testes verdes.
- CI deste commit (run 51616132932), concluído: toda a mutação das specs do diff verde; na suíte, vermelha só a parte 1/10, pelo A1, que também derruba o agregador `bateria`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O delta não toca dependência, workflow nem credencial. Li o delta e não vi segredo; não rodei varredor de segredos.
