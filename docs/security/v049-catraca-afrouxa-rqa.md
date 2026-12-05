---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-afrouxa-rqa
commit: 3d795a19cd91c5f47cdcb6278729c0111688ab4d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1187, I-230, conserto C1)

Gatilhos: controle do Forge (catraca, portão do merge), rótulo de exceção do dono.

Lido: o diff do head `3d795a19` contra a base `58124e9e` (`tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v049-catraca-afrouxa-rqa-2.json`) e `.github/workflows/catraca.yml` (só para os eventos e a origem de `PR_TITULO`). Conferido contra os ataques T1 a T6 de `docs/security/v049-catraca-afrouxa-rqa-ataques.md` (E1.222).

## Os ataques contra o conserto
- **T1 (marca mascara defeito): cai.** `tests/catraca.py:2605-2608` põe em `custo` toda violação cujo ID (`<R-ID>:`, formato da docstring `:15` e de `msg`, `:63-64`) não está no `[afrouxa-regra: ...]`, e `custo` não vazio impede a espera de `:2628`. Teste `test_a_r_qa_nao_declarado_sem_rotulo_e_defeito`: rc 1, R-QA na saída, sem "espera".
- **T2 (rótulo libera regra não declarada): cai.** O mesmo `custo` fecha `rotulo_liberado` (`:2610-2611`), `rotulo_vale_pelo_conteudo` (`:2618`) e o caminho do PR mesclado (`:2620-2623`). Teste `test_b_rotulo_nao_libera_o_r_qa_nao_declarado`, com o ID fora da marca e colado a outra palavra (`XR-QA`, `R-QAx`): rc 1, sem `liberada:`.
- **T4, T5, T6: seguem fechados.** O conserto só acrescenta itens a `custo`; nunca o esvazia. R-CUSTO e `NAO_LIBERAVEL` continuam fora mesmo declarados (`:2602`, teste `test_custo_e_defeito_mesmo_com_o_titulo`).
- **T3 (título editado depois do rótulo): continua aberto, como o pedido decidiu.** A E1.223 adia o C2 ("o C2 fica para depois"). O workflow roda no evento `edited` (`.github/workflows/catraca.yml:8`), e o título lido é o atual (`:55`), sem amarração ao instante do rótulo. Por isso o autor pode acrescentar um ID depois do rótulo e liberar a regra sem push. Isso não é caminho novo, porque na base o rótulo já liberava toda regra liberável. O conserto reduz o T2 ao T3, que é detectável (o `renamed` fica no histórico do PR). O C2 segue como cartão pendente do I-230.

## Caminho novo
Não encontrei nenhum. A falha é fechada nos três casos que conferi:
- sem `PR_TITULO` (execução local), vale só R-CONFORMIDADE;
- violação sem prefixo `R-` não está declarada, então não é liberada;
- ID em minúsculas ou com caractere invisível não casa com `\bR-[A-Z]+(?:-[A-Z]+)*\b`, então não declara nada.

Todo ID que declara está escrito no próprio título, à vista do dono que rotula. Nenhum outro consumidor do rótulo fica de fora: `rotulo_liberado` e `rotulo_vale_pelo_conteudo` só existem em `tests/catraca.py`. No CI, a catraca roda a cópia da base (`catraca.yml:57-62`), e por isso o PR não afrouxa a própria regra. A troca `ADR 0003` → `R-CONTRIB ADR 0003` em `tests/test_catraca.py:5136` e `:5503`, e o `PR_TITULO` de `LinhaDeComando` (`:2481`), só acrescentam a declaração que a regra nova exige e não afrouxam nenhuma asserção. Os mutantes M1 a M3 cobrem as duas linhas da guarda.

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei os 5 testes de abuso da classe `EsperaNaoEVermelho` (a, b, c, e e o de custo): `Ran 5 tests ... OK`. O CI do head está verde (`gh pr checks 1187`), e o único pendente é `bateria (espera parecer)`, que espera este parecer. Não rodei a suíte nem o mutante: carga de 15 a 69 na máquina, acima do limite de 8 do brief. Leitura estática e só ferramentas locais.
