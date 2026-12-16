---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-mutantes
commit: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (PR 1553, spec m15-provas-gera, E1.2468)

1ª rodada, head a0d80dc3, dois commits sobre a base dac4e3ba. Diff inteiro lido: 5 linhas em 2 arquivos, a troca de dois mutantes em `tests/mutantes/m15-provas-gera.json:79-88` e o fragmento `changelog.d/v049-ci-diario-mutantes.md`. Nenhum código de produção, workflow, hook ou teste muda; só o alvo das duas trocas. CI do head (run 49714217924, headSha a0d80dc3): suíte 1 a 10, instalação, bateria, catraca, teto de pulados e `mutação (specs do diff)` da spec verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7 verde

## Gatilhos
Gatilhos: spec de mutantes de um controle do Forge (guarda de `provas gerar`: comando recusado e espera recusada ficam fora do arquivo de provas)

## Achados

## Sondas

## Detalhe dos achados
**O mutante segue apontando a guarda de controle, não para longe dela (pergunta do brief).** O caminho de `provas gerar` é `bin/forge_provas.py:15-37` (`provas_reexecutaveis`), que chama `espera_da_pq` (`bin/forge-check:7889-7891`) e decide em `bin/forge_provas.py:33` o que vira prova e o que vai a `fora:`. As duas trocas agora caem exatamente aí: a de `return None if motivo else espera_do_script` em `bin/forge-check:7891` (comando recusado não lê a espera) e a de `if motivo or espera is None:` em `bin/forge_provas.py:33` (espera recusada sai fora). O `de` de cada uma é único no seu arquivo (uma ocorrência), então o mutante não pode cair noutro trecho.

**O alvo antigo era o desvio.** Os textos antigos seguem existindo em `bin/forge-check:12700-12701`, mas no laço da conferência das provas (PQ reexecutada pelo `forge-check entrega`), outro comando, que o teste declarado da spec não exercita; a spec antiga, depois do refactor que moveu a lógica para `bin/forge_provas.py`, mutava código fora do caminho da guarda e o mutante sobrevivia sem dizer nada sobre ela. A correção devolve o mutante ao controle; não há afrouxamento.

**Prova executada.** `bin/forge-mutante tests/mutantes/m15-provas-gera.json` só com as duas trocas, no head a0d80dc3: as duas morrem (`bin/forge-check:7891` e `bin/forge_provas.py:33`) com o teste declarado `tests.test_brief_gravar.ProvasGerar.test_so_a_lista_do_script_entra_e_a_espera_sem_rc0_ganha_o_prefixo`, que não mudou. `bin/forge-mutante --conferir --base dac4e3ba`: "o trecho de cada spec do diff está no lugar". Os demais mutantes da spec e os testes declarados ficam como estavam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, do código no head (`bin/forge_provas.py`, `bin/forge-check`) e rodada local do `bin/forge-mutante` nas duas trocas e no `--conferir`; a suíte inteira fica no CI do head, verde. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
