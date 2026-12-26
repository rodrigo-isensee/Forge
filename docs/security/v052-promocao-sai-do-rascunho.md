---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: ad6989405766d23df8bb84082ddd7a8b0ce92607
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, E900.460 (PR 1807, volta E900.432)

Reprovado por um bloqueante, de correção pequena: o A1 anterior fechou nos casos que listei, mas não por inteiro. O resto da volta está certo.

Gatilhos: controles do Forge (`hooks/parecer.py`, `hooks/_comum.py`, `scripts/promover-homolog.py`).

- ci: ad6989405766d23df8bb84082ddd7a8b0ce92607 verde

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:228 · a garantia de ler os objetos como o remoto os tem não vale por inteiro no último passo da conferência (reproduzido, S1 a S3). Correção: completar a guarda, nos dois modos do script, com teste e mutante. O detalhe vai ao autor pelo Jarvis.

## Sondas
- S1 · gh pr ready promocao/0.2.0 (brinquedo, parecer da release desatualizado, estado local 3) · espera: rc=2 · obtido: rc=0
- S2 · scripts/promover-homolog.py --conferir-ref <sha> (brinquedo, a mesma marca e o mesmo estado de S1) · espera: rc=1 · obtido: rc=0
- S3 · scripts/promover-homolog.py --dry-run (brinquedo, a mesma marca e o mesmo estado de S1) · espera: rc=1 · obtido: rc=0

## Achados anteriores
Delta lido: `9945de765..ad6989405`, em `hooks/`, `scripts/`, `docs/`, `changelog.d/` e nos dois arquivos de teste.

| Achado | Estado | Prova |
|---|---|---|
| Segurança A1 e review A1 | parcial | Os casos das sondas anteriores agora recusam com `rc=2`. Falta o A1 acima. |
| Segurança A2 e review A5 | sem objeto | A junção saiu; o `gh pr merge` da promoção volta a pedir o parecer. |
| Segurança A3 | fechado | `conferir_origin`: seis endereços diferentes do Forge recusaram. |
| Segurança A4, review A2 e A3 | fechado | Prazo de 40 s com carga 0, 2,5 e 4,0 por núcleo, e recusa ao vencer (testes de `Prazo`). |
| Review A4 e QA A2 | sem objeto | A leitura dos checks saiu com a junção. |
| Review A6 | fechado | `docs/hooks.md` descreve a promoção e o prazo de 45 s. |
| QA A1 | fechado | A recusa diz o que falta, até 2000 caracteres, sem caractere de controle. |

## Respostas às perguntas
1. **Cada bloqueante está fechado, com teste que cai sem o conserto?** O prazo sob carga, sim. O A1, em parte: os casos listados antes têm teste e mutante; o das sondas acima, não.
2. **A saída da junção tirou só o que era dela?** Sim. Em `hooks/parecer.py`, a função `merge_de_pr` ficou idêntica à da develop, e `JuncaoRecusada` prova que a marca aprovada segue pedindo parecer. As recusas do `ready` mantêm os seus testes; saíram os de checks e de opções do merge.
3. **A volta abriu algo novo?** Não. O caso do A1 não nasceu nesta volta; eu não o tinha listado.
4. **O mutante corrigido no último commit morre?** Sim: a guarda da leitura da versão da homolog (`hooks/parecer.py`, `versao_no_commit`) está em `tests/mutantes/v052-promocao-sai-do-rascunho-3.json`, e o job dessa spec está verde no CI deste head.

## Há afrouxamento real de controle?
**afrouxamento real: sim.** O hook passa a aceitar do agente um comando que a develop recusa: `gh pr ready promocao/<versão>`, com a conferência aprovada. É o que a ordem do dono de 25/12, 22:14, manda para a homolog, e o título do PR declara. A junção, que ia além, saiu. O efeito do A1 aceita além do declarado; por isso bloqueia.

Severidade do A1: baixa. O comando só tira o PR do rascunho, nada entra na homolog por ele, e os checks exigidos pelo servidor não mudam. Bloqueia por ser defeito provado na garantia que a volta declara. Esforço P; dono: o autor.

## Provas
- `tests.test_hook_promocao_sai_do_rascunho`: 30 testes, `OK`; `tests.test_promover_homolog.RefsPeloNomeInteiro`: 7 testes, `OK`, na cópia de revisão.
- Sondas só em repositório de brinquedo, com remoto local e `gh` falso. Nos controles, a mesma marca sem o estado local alterado recusou; a marca aprovada passou.
- Nove referências locais de nome parecido e onze formas do comando fora da aceita: todas recusadas.
- Suíte, `bateria (python 3.14)` e mutação das seis specs do diff: verdes no CI do commit revisado. A `catraca` espera o rótulo do dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes do diff. O `gh` real não foi exercitado nesse comando.
