---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: 793280d18e8dd708096497a95f42462217bede7a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1731, leitura do git no controle, no decisor e no reuso da suíte, E1.3861)

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_controle.py`, `bin/forge_decisor.py`, `scripts/suite-paralela.py`).

## Conclusão
Reprovado por um bloqueante, de correção pequena: uma guarda que mudou de arquivo ficou sem prova, e a mutação do CI está vermelha por isso.

**As leituras prometidas ficaram no caminho protegido?** Sim. A lista de mudados do controle, as quatro leituras do decisor e as do reuso do resultado verde saem por `git_neutro` (`bin/forge_controle.py:50`), que usa o `git()` do `bin/forge-check:677`. Falha de leitura sai como código 1, sem recuo para outra leitura. O `add` e o `commit` do salvamento seguem no git comum, com as recusas de antes (`R-VERIFY`).

**As isenções têm motivo verdadeiro?** Sim, as duas. A condição saiu junto com a função que a continha, e o `git()` do `bin/forge-check` a aplica; a guarda no lugar novo está provada, com a spec `v0480-d5-filtro-decisao-4.json` verde no CI.

**Cada guarda tem mutante que a prova no lugar novo?** Não: falta a do A1. As outras specs do diff estão verdes no CI.

**afrouxamento real: não.** Nenhuma regra, recusa ou limiar sai. O salvamento ganha uma recusa, e a suíte passa a reprovar quando não lê o estado da árvore. O A1 é falta de prova, não guarda removida.

## Achados
- A1 (bloqueante) bin/forge_decisor.py:59 · `sys.path.append` põe a pasta no fim da busca: carrega o primeiro `forge_controle` achado, não o vizinho que a docstring promete. A guarda "sem o git, a confirmação não vale" sobrevive na mutação do CI (`v0480-d5-filtro-decisao.json`).

## Sondas
- S1 · forge-mutante tests/mutantes/v0480-d5-filtro-decisao.json --base d0b4f7998 (CI, run 51600956155) · espera: todos morreram · obtido: 7 morreram e 1 sobreviveu, em bin/forge_controle.py:57

## Detalhe dos achados
**A1.** Evidência: `bin/forge_decisor.py:59-60` e o job da mutação no CI. Reproduzi numa cópia descartável: com a guarda trocada, o teste declarado passa quando outra cópia de `bin/` vem antes na busca, e dá erro quando a busca só alcança a vizinha. Pelo comando `forge-check decisoes`, a pasta do próprio script vem primeiro e o módulo certo é carregado; não achei caminho de ataque. É bloqueante por ser defeito provado, com check obrigatório vermelho. Severidade: baixa. Correção mínima: carregar o módulo pelo caminho do arquivo, como já faz `controle()` em `scripts/suite-paralela.py:406`, ou pôr a pasta no início da busca (ensaiei esta: o teste passa a acusar a troca, e `tests.test_decisor` e `tests.test_controle_git_neutro` seguem verdes). Esforço P. Dono: `tech-lead`.

## Provas executadas
- `tests.test_controle_git_neutro`, `tests.test_forge_controle`, `tests.test_suite_reuso` e `tests.test_decisor` na minha cópia: 108 testes verdes.
- CI deste commit (run 51600956155): a falha lida é a mutação do A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Li o diff e não vi segredo; não rodei varredor de segredos.
