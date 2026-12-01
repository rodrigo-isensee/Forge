---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-resto
commit: bef1b4b70a0ace6ed2cf6c66304a0e1311bca3ed
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1122, F5.3: limite de 150 linhas na catraca do texto do PR)

Etapa E14.1213, 1.ª rodada. Diff `e0e251db...bef1b4b7` (5 arquivos: `tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v048-f5-tamanho-resto.json`, `skills/engineering-practices/tamanho-por-item.md`, fragmento do changelog).

- ci: bef1b4b70a0ace6ed2cf6c66304a0e1311bca3ed verde

Lido em `gh run list --commit bef1b4b7`: CI (run 46750138821, suíte 10/10, bateria, instalação, teto de pulados) e Catraca (run 46750138781, `catraca (conferência)`) concluídos em success. O `gh pr checks 1122` mostra o head atual b99b113e (só o parecer do QA, `docs/qa/`) com os checks ainda pendentes.

## Achados
- A1 (recomendado) tests/catraca.py:2134 · o `next()` sem padrão depende de `tamanho_na_abertura` e da linha 2134 aplicarem a mesma regra; se divergirem, a catraca cai com StopIteration em vez da recusa. Com `next(..., None)` e o ramo explícito, M4 e M5 morrem por asserção.

## Parecer
**Aprovado.**

**Decisão do dono de 30/11 08:13** ("tire a trava e deixe o limite de 150 linhas só no teste do GitHub"): cumprida. O diff não toca `hooks/` (0 arquivos), e na branch nenhum hook usa `forge_tamanho` nem `tamanho_na_abertura`. O limite entra só no modo `pr-texto` da catraca, que o `catraca.yml` roda só com `github.base_ref == 'develop'`. Como `tests/catraca.py` é protegido, o PR roda a catraca da base (`CATRACA_DA_BASE`) e a regra nova só passa a valer depois do merge. É o esperado.

**Aperta, não afrouxa:** a função só soma violações ao `pr-texto` (`viol + violacoes_do_tamanho(...)`) e não tira nenhuma das que já existiam (`violacoes_do_texto` e `violacoes_do_t1` seguem na soma). A exceção reaproveita a mesma regra do `forge-check pr` (`tem_motivo` com `<n> >= total`), sem forma nova mais frouxa. O git que falha levanta `ErroDeGit`, então a falha é fechada. A marca `[afrouxa-regra: ...]` do título está ali por tocar um arquivo protegido, e o texto diz que endurece.

**Mutantes M3, M4 e M5 (mortos por erro):** rodei `bin/forge-mutante` na spec (rev bef1b4b7), e os 6 morreram. Depois apliquei M3 a M5 à mão numa cópia descartável:
- M3: `AttributeError` em `None.items()`. O teste exige `ErroDeGit` com `(H1)`, e o mutante troca o erro tipado e a mensagem por um traceback. A morte é legítima, porque o contrato testado é a exceção tipada.
- M4 e M5: `StopIteration` do `next()` da linha 2134, sem padrão. Pela CLI com M5 (151 linhas, corpo sem a linha), o `pr-texto` sai com rc=1 e traceback. O portão continua fechado, mas sem a mensagem e sem o corte. M5 também morre por asserção em `test_modo_pr_texto_soma_o_tamanho_com_o_corpo_do_pr`, que não está declarado para ele. As mortes valem, porque os testes declarados não passam com os mutantes, mas só porque o `next()` sem padrão derruba o processo. Isso fica como A1, recomendado: a invariante existe (a recusa `None` com `total > teto` implica `tem_motivo`, e daí uma linha casa), então não há defeito provado.

**Leitura:** o código é pequeno, os nomes estão claros e não há duplicação, exceto o `numstat`, que é lido duas vezes (uma aqui e outra em `tamanho_na_abertura`; é custo de um `git diff` e não pesa). Os testes cobrem 150/151, a linha válida, a linha menor que o medido, só testes, o git que falha e a soma no `main`. Teste com subprocesso: nenhum (chamam a função e o `main` no mesmo processo). Os commits seguem o formato Conventional Commits em português, um para o código e o teste e outro para a documentação. Tamanho: 0 linhas de código pela conta do H1 (só `tests/` e documentação).

**Rodado aqui:** `tests.test_catraca.TamanhoNoTextoDoPr` e `T1NoTextoDoPr`, 19 testes OK. A suíte inteira não foi rodada, porque vale o CI acima.

**Pendente fora deste PR (declarado no texto):** a volta que mede o numstat acumulado em `bin/forge-check` (`gerar_volta`) fica para um cartão próprio.
