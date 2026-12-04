---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 1f689684b983c72da5dc4cd6ce72985dbf150982
parecer: reprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (E1.63, PR 1160, corte C2 do G2, revalidação da volta E1.60)

Gatilhos: workflow de CI em `PROTEGIDOS` (`.github/workflows/catraca.yml`), guarda de R-CUSTO (teste C1 do vigia).

- ci: 1f689684b983c72da5dc4cd6ce72985dbf150982 incompleto (run 47240529541: "bateria (passos)" e "instalação (python 3.14)" pendentes na leitura; catraca, bateria (pareceres) e árvore já provada verdes; o veredito reprovado não depende deles)

Delta lido: `forge-check parecer delta` (47fe547d..1f689684) põe `tests/test_forge_vigia.py` e `tests/mutantes/v049-g2-c2-catraca.json` fora do domínio; relidos por serem teste de controle (guarda de R-CUSTO) e por o brief pedir o fechamento do A1. Rodada anterior no git (commit 1d78d574).

Achados anteriores: A1 (matriz num job da catraca) **fechado** na forma canônica: `tests/test_forge_vigia.py:443` exige zero `^    strategy:`; `forge-mutante --processos 1 tests/mutantes/v049-g2-c2-catraca.json` dá M1 morreu (`catraca.yml:34`, job conferencia) e M2 morreu (`catraca.yml:100`, job catraca). A grafia alternativa da mesma chave segue aberta (A2).

## Achados
- A2 (bloqueante) tests/test_forge_vigia.py:443 · A asserção casa só a grafia canônica: `"strategy":`, `'strategy':` e `strategy :` (a mesma chave em YAML) põem a matriz no job e o teste passa (S1-S3). Correção: `assertNotIn("strategy", jobs)` e `assertNotIn("matrix", jobs)`, mais um mutante M3 com a chave entre aspas.

## Sondas
- S1 · catraca.yml com `    "strategy":` / `      matrix:` / `        n: [1, 2, 3, 4, 5, 6, 7, 8]` inserido depois de `    timeout-minutes: 10` (job conferencia), checado pelas asserções do teste numa cópia em memória · espera: falha · obtido: passa
- S2 · igual a S1 com `    'strategy':` · espera: falha · obtido: passa
- S3 · igual a S1 com `    strategy :` · espera: falha · obtido: passa

## Detalhe dos achados
A2. Evidência: `tests/test_forge_vigia.py:443`. As demais asserções do teste falham fechado diante de grafia alternativa (exigem contagem exata: dois `timeout-minutes` em `:440-441`, dois `runs-on` em `:445`, um `needs` em `:446`), mas a de `strategy` é de ausência e falha aberta: grafia que o regex não casa conta como ausente. Caminho: mudança futura no `catraca.yml` com a chave entre aspas (forma comum em workflow, como `"on":`) ou com espaço antes dos dois pontos; a exceção do C1 (`:428-429`) segue valendo e o `ready_for_review` dispara N jobs, o mesmo efeito do A1. É a resposta à pergunta do brief: a exceção ainda deixa outro caminho para multiplicar rodadas. Severidade baixa (repositório público, minuto sem cobrança; o `catraca.yml` passa por este portão), bloqueante por ser defeito provado em controle com gatilho e caminho de `PROTEGIDOS` (R-SEGURANCA). Correção mínima: trocar a linha `:443` por `self.assertNotIn("strategy", jobs)` e `self.assertNotIn("matrix", jobs)` (nenhuma das duas palavras aparece hoje depois de `jobs:`, conferido; as quatro grafias de S1-S3 e a canônica ficam barradas); acrescentar à spec um M3 com `"strategy":` entre aspas. Esforço P. Dono: autor do PR (quem escreveu E1.60).

Outros caminhos de multiplicar rodadas, conferidos na leitura: job novo (lista exata de nomes, `:439`), workflow reutilizável (`uses:` no job, `:444`), runner maior (`:445`), disparo de outro workflow por passo (o token da conferência tem `actions: read`, sem escrita; o agregador tem `permissions: {}`), rodadas paralelas (`concurrency` por PR com `cancel-in-progress: false`, em série). Nenhum outro aberto.

## Afrouxa
`afrouxa: sim`, como no parecer anterior: o C1 deixa de afirmar a ausência de `ready_for_review` no `catraca.yml`; a compensação é o teste da exceção, incompleto até A2. Rótulo é decisão do dono (R-CONFORMIDADE, R-DECISAO).

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: `tests.test_forge_vigia.Custo` (10 testes, OK), o forge-mutante da spec do item (carga abaixo de 8) e S1-S3 numa cópia das asserções em memória, sem tocar a árvore. Ferramentas de workflow e de segredos da skill não estão no PATH (lacuna). Suíte inteira não rodada aqui (ordem do dono): vale o CI do head.
