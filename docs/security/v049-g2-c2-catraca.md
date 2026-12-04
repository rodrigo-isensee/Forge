---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 47fe547daf1869bb8de6d67f17f99ee983020194
parecer: reprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (E1.55, PR 1160, corte C2 do G2, revalidação da volta E1.52)

Gatilhos: workflow de CI em `PROTEGIDOS` (`.github/workflows/catraca.yml`), guarda de R-CUSTO (teste C1 do vigia).

- ci: 47fe547daf1869bb8de6d67f17f99ee983020194 incompleto (run 47235479647: "suíte (python 3.12, parte 7/10)" pendente na leitura; o resto verde, catraca inclusa)

Delta lido: `git diff cf9d92f7..47fe547d` sem a base, 1 arquivo, `tests/test_forge_vigia.py:428-444`. O `forge-check parecer delta` o põe fora do domínio, mas o brief pede a releitura: é teste de controle (guarda de R-CUSTO), relido por inteiro. O resto do PR segue aprovado no parecer anterior (commit cf9d92f7, no git).

## Achados
- A1 (bloqueante) tests/test_forge_vigia.py:437 · O teste da exceção não barra `strategy:`/`matrix:` num job existente: a matriz multiplica a conferência (até 256 rodadas de 10 min) no ready_for_review e passa (S1). O corpo diz cobrir "matriz". Correção: exigir zero `^    strategy:` nos jobs.

## Sondas
- S1 · checagem do teste aplicada ao catraca.yml com `strategy: matrix: n: [0..255]` inserido no job conferencia depois do timeout-minutes · espera: falha (exceção perde a validade) · obtido: passa, todas as asserções verdes

## Detalhe dos achados
A1. Evidência: `tests/test_forge_vigia.py:437-444` conferem nomes de job, `timeout-minutes` por job, `uses:` e `runs-on` por job, e `needs`, mas nada sobre `strategy`. Caminho: uma mudança futura no `catraca.yml` (agente ou PR) põe uma matriz na `conferencia`; a exceção do C1 (`:428-429`) segue valendo e o gatilho `ready_for_review` passa a disparar N jobs; o teto de 10+5 min é por job, não por rodada. O ataque está listado no corpo do PR ("Job novo e pesado (matriz, suíte)") como coberto pela lista de jobs, o que não é verdade para a matriz dentro de um job já listado: defeito provado na guarda que a volta E1.52 criou para compensar o afrouxamento. Severidade baixa (repositório público, minuto sem cobrança; a mudança no `catraca.yml` ainda passa pela catraca e por este portão), mas bloqueante por ser defeito provado num controle com gatilho. Correção mínima: `self.assertEqual(re.findall(r"^    strategy:", jobs, re.M), [])` no teste novo, com o mutante da matriz rodado. Esforço P. Dono: autor do PR (quem escreveu E1.52).
Demais ataques do corpo, sondados na mesma réplica das asserções: job novo com comentário na chave, job novo com runner maior, `timeout-minutes` por expressão e `runs-on` em lista falham todos (detectados). A exceção é por nome (`catraca.yml`) e só para `ready_for_review`; `converted_to_draft` segue checado em todo arquivo (`:427-430`).

## Afrouxa
`afrouxa: sim`: o C1 (guarda de R-CUSTO) deixa de afirmar a ausência de `ready_for_review` num arquivo. A compensação é o teste novo, que fica incompleto até A1. O rótulo é decisão do dono (R-CONFORMIDADE, R-DECISAO); o `catraca.yml` já pede rótulo por estar em `PROTEGIDOS`.

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: `tests.test_forge_vigia.Custo` e `tests.test_ci_workflow` (23 testes, OK) e a sonda S1 numa cópia das asserções em memória, sem tocar a árvore. Ferramentas de workflow e de segredos da skill não estão no PATH (lacuna). Suíte inteira não rodada aqui (ordem do dono): vale o CI do head.
