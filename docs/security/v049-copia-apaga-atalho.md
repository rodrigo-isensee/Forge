---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-atalho
commit: 228758fd95e4c2fadcb532f0e962dd7e4d4d0d3b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1642 (corte A3 do COPIA-APAGA-AO-ENVIAR)

Etapa E1.3254. Código revisado: `scripts/jarvis`, `scripts/jarvis-forge`, `tests/test_jarvis_soltar.py`, `tests/test_jarvis_limpa_wt.py`, o mapa do `bin/forge-testes` e as specs de mutantes, de `7c1ae84` a `228758fd9`. Revisado contra o modelo de ameaças `docs/security/ameacas/v049-copia-apaga-ao-enviar.md` (seção 7), com foco no A14 e, de passagem, no A17c e no A18.

## Gatilhos
Gatilhos: processo novo fora do sandbox que corre ao lado do sandbox vivo, remoção de pasta (pela ferramenta chamada), fila gravável pelo agente lida fora do sandbox.

## Achados
- A1 (recomendado) scripts/jarvis-forge:165 · A14: a guarda da vigente pede só '"--entregues"', que a develop já tem sem o M14 (P5a) e sem o M10 (P5b). Vigente parada entre o A1 e o P5a roda o laço sem segurar os autores. Guarde também 'def retomaveis' na forge-copia e 'def recusar_retomada_sem_copia' no hooks/agentes.py.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `scripts/jarvis-forge:165` confere a vigente só pelo texto `"--entregues"`. A sonda (só leitura) `git show origin/develop:bin/forge-copia` deu 1 ocorrência de `"--entregues"` e 0 de `def retomaveis` (develop em `6526cd1`): o modo do A1 já está na develop, e o M14 (PR 1645) e o M10 (PR 1647) ainda não. O `jarvis-forge` roda do plugin instalado (trampolim, `scripts/instalar-atalho.sh:4`), mas a ferramenta e os hooks vêm da vigente. Caminho (acidente, A14a): a vigente fica parada (mudança local, outra branch ou sem rede, casos que o próprio atalho só avisa) num commit entre o A1 e o P5a, e o plugin instalado já traz este corte. O laço solta, até 10 min depois da entrega, a cópia de um autor retomável, e a retomada cai numa pasta sumida (A10, que o A14 sobe para média). Severidade: baixa (exige a vigente atrasada numa janela certa). Correção mínima: em `soltar_entregues` do `scripts/jarvis-forge`, além do `"--entregues"`, exigir `def retomaveis` em `$vigente/bin/forge-copia` e `def recusar_retomada_sem_copia` em `$vigente/hooks/agentes.py`. O mesmo em `scripts/jarvis` (`pode_limpar`, `:189-196`, com `$raiz`) transforma em código a ordem de merge que hoje só o brief garante ("merge só depois do P5a e do P5b"): sem os dois, nem laço nem passada final. Teste: uma vigente falsa com `"--entregues"` e sem os marcadores não chama a ferramenta (como o `test_vigente_sem_o_modo_nao_chama`). Esforço P. Dono: `tech-lead`.

**Condição do merge (A14, M14 e M10).** O M14 e o M10 não estão neste PR nem na base dele (`7c1ae84`). A seção 7.3 (P5) do modelo pede os dois antes do laço. Este parecer vale para o merge só depois dos PRs 1645 e 1647 na develop. Se o A1 for corrigido como acima, a ordem passa a ser garantida pelo código.

**Mitigações conferidas neste corte:**
- A17c (M17, item 3): o laço tem grupo de processos próprio (`set -m`). O fechar e o `trap ... EXIT` mandam o sinal ao grupo e esperam o fim antes da passada final (`scripts/jarvis:213-224,239-240`; `scripts/jarvis-forge:172-184,461,498`). Teste: `test_fechar_mata_o_laco_e_a_passada_em_curso_e_roda_a_final`. O `wait` não tem teto, mas a ferramenta não trata o `SIGTERM` e morre na hora. Sem achado.
- Fila forjada: só arquivo regular, sem link e não vazia, e o registro sem link (`scripts/jarvis:205`, `scripts/jarvis-forge:164`). Teste: `test_sem_fila_vazia_link_ou_pasta_nao_chama`. Quem lê a fila é a ferramenta (M16, fora deste corte).
- Ferramenta: a do plugin pelas guardas do fechar, num interpretador isolado (`-I`) (`scripts/jarvis:189-196,207`), e a da vigente com o modo, nunca a do `~/Forge` nem a do PATH (`scripts/jarvis-forge:165-167`). Os testes `test_vigente_sem_o_modo_nao_chama` e o da ferramenta isolada do `test_jarvis_limpa_wt` cobrem isso.
- A saída vai só ao `soltar-<projeto>.log`, com `umask 077` (`test_saida_no_registro_e_nao_na_tela`). Há um laço só por atalho através das reaberturas (`test_um_laco_so_atravessa_as_reaberturas`). Com `FORGE_LIMPEZA=0`, não há laço (`test_forge_limpeza_0_nao_cria_laco`). O `FORGE_SOLTAR_S` passa por expressão regular e base 10 (`test_forge_soltar_s_invalido_volta_a_600`).
- GH-TOKEN-NO-TMUX: o laço nasce antes da leitura do token (`scripts/jarvis-forge:462`) e nunca o herda.

**Cartões fora deste corte (ao `tech-lead`):**
- M17, item 2: a `forge-copia` não trata o `SIGTERM`. O `ls-remote` roda em sessão própria (`bin/forge-copia:862`). Se o fechar mata a passada no meio da consulta, o `git`/`ssh` fica órfão até o fim da conexão. Disponibilidade, baixa.
- M18, item 1: sob `SANDBOX_RUNTIME` herdado, o laço fica inerte e não avisa nada na tela. O desenho manda a saída só ao registro. Disponibilidade, baixa.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Suíte: CI do head `228758fd9` verde (run 50911508358, todas as partes da suíte, mutação e instalação). O único check pendente é o `bateria (espera parecer)`. Rodados aqui: `tests.test_jarvis_soltar` e `tests.test_jarvis_limpa_wt` (36 testes, OK) e o `shellcheck` nos dois atalhos (limpo). Faltaram no PATH: `gitleaks`, `zizmor`, `actionlint`, Semgrep e `osv-scanner`. O diff não toca workflow nem dependência, e a varredura de segredos fica com o passo Segredo do CI.
