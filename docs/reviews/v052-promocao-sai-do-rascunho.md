---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: ad6989405766d23df8bb84082ddd7a8b0ce92607
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, E900.461 (PR 1807, volta E900.432)

Reprovado por um bloqueante, o mesmo da segurança, de correção pequena. Os meus dois bloqueantes anteriores estão fechados com teste, e a junção saiu limpa.

- ci: ad6989405766d23df8bb84082ddd7a8b0ce92607 verde

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:228 · a guarda da release cobre só uma das formas locais de trocar a leitura dos objetos; com outra, a marca de parecer desatualizado passa (S1 a S3). Correção: completar a guarda nos dois modos, com teste e mutante. É o A1 da segurança; detalhe pelo Jarvis.
- A2 (recomendado) scripts/promover-homolog.py:72 · o motivo do `teto: excedido` no corpo não se sustenta: o script pode entrar antes do hook, e essa parte fica verde sozinha sobre a base. Correção: cortar em dois PRs, o script primeiro, ou corrigir o motivo no corpo.
- A3 (recomendado) hooks/parecer.py:44 · falta o espaço depois da vírgula em `OPACO,OPCAO_DE_REAVALIACAO`; a linha muda sem precisar. Correção: repor o espaço.

## Sondas
- S1 · gh pr ready promocao/0.2.0 (brinquedo, código mudado depois do parecer da release, estado local alterado) · espera: rc=2 · obtido: rc=0
- S2 · scripts/promover-homolog.py --conferir-ref <sha> (brinquedo, a mesma marca e o mesmo estado de S1) · espera: rc=1 · obtido: rc=0
- S3 · scripts/promover-homolog.py --dry-run (brinquedo, a mesma marca e o mesmo estado de S1) · espera: rc=1 · obtido: rc=0

## Achados anteriores
Delta lido: `9945de765..ad6989405`, inteiro.

| Achado | Estado | Prova |
|---|---|---|
| Review A1 e segurança A1 | parcial | A homolog vai pelo sha lido do remoto (`--homolog`) e as refs se leem pelo nome inteiro, com testes e mutantes. Falta o A1 acima. |
| Review A2 e segurança A4 | fechado | O prazo de 40 s é escolhido antes da saída pela carga; `test_40_s_tambem_com_a_maquina_carregada` cobre 0, 2,5 e 4,0 por núcleo, com mutante. |
| Review A3 | fechado | O mesmo teste. |
| Review A4 e A5, segurança A2, QA A2 | sem objeto | A junção saiu, com a leitura dos checks. |
| Review A6 | fechado | `docs/hooks.md` descreve a promoção e o prazo de 45 s. |
| Segurança A3 | fechado | `conferir_origin`, com teste e mutante. |
| QA A1 | fechado | A recusa traz tudo o que falta, até 2000 caracteres. |

## Respostas às perguntas
1. **Cada bloqueante está fechado, com teste que cai sem o conserto?** O do prazo, sim. O da leitura local, em parte: os casos listados antes têm teste e mutante verde no CI; o das sondas acima, não.
2. **A saída da junção tirou só o que era dela?** Sim. Saíram 10 mutantes, todos do merge ou dos checks. `JuncaoRecusada` prova que o `gh pr merge` da marca aprovada segue pedindo o parecer, e as recusas do `ready` mantêm os testes. As specs foram de 39 para 56 mutantes.
3. **A volta abriu algo novo?** Defeito, não. O caso do A1 já existia; a guarda nova da release é que ficou incompleta.
4. **As 203 linhas se justificam pela exceção declarada?** Pela letra do H1, não. O corpo diz que o corte deixaria o hook chamando uma opção que não existe; isso só vale se o hook entrar primeiro. O script (66 linhas) com os testes dele, sobre a base `385cc24ba`, passou nos 84 testes; o hook fica com 137. Não bloqueia: a catraca aceita a linha declarada, e o comportamento foi revisado inteiro (A2).

## Há afrouxamento real?
**afrouxamento real: sim.** O hook passa a aceitar do agente o `gh pr ready promocao/<versão>` que a develop recusa, quando a conferência aprova. É o que a ordem do dono de 25/12, 22:14, manda, e o título do PR declara. A junção, que ia além, saiu. O A1 ainda aceita além do declarado.

## Provas
- `tests.test_hook_promocao_sai_do_rascunho` e `tests.test_promover_homolog.RefsPeloNomeInteiro`: 37 testes, `OK`, na cópia de revisão.
- Controle das sondas: a mesma marca, sem o estado local alterado, saiu com `rc=2`, `rc=1` e `rc=1`.
- Suíte, `bateria (python 3.14)` e mutação das seis specs do diff: verdes no CI do commit revisado. O `gh` real não foi exercitado nesse comando.
