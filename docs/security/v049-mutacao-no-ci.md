---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: a8be3edfd58d98d2c70436b8aff456b076b0a958
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1935, PR 1447, revalidação da volta E1.1925)

Gatilhos: CI/workflow (agregador do check exigido), controle do Forge (JOBS_DO_AGREGADOR, `checks_ruins`, asserção F6).

Delta lido (`forge-check parecer delta`, 27c9c9ef..42430017): `.github/workflows/ci.yml` (só o comentário do job `mutacao`) e `bin/forge-check` (`checks_ruins` com a família ` (*)` e o par em JOBS_DO_AGREGADOR). Relidos, por serem controle do Forge marcados fora do domínio pela ferramenta: `tests/test_suite_partes.py` (F6, `partir_o_ci`, `quem_roda_o_mutante`) e `tests/test_forge_pronto.py` (paridade de JOBS_DO_AGREGADOR e a perna). Depois de a8be3edf, só commits de parecer (42430017, cc65fdb3).

- ci: cc65fdb3b5e4f321327a89113d32090324d74dff (head do PR; código igual a a8be3edf) verde: todos os checks em pass ou skipping; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 1 (A4) · informativa 1 (A3). Veredito: reprovado (A4 é defeito provado por sonda na guarda F6, no código novo do delta).

Estado dos anteriores:
- A1: corrigido. `bin/forge-check:1812` casa a família `... (*)` pelo prefixo `<base> (` e exige cada perna em pass; S1 de novo com o PR vivo: nenhum ruim de mutação (só as duas esperas). Família sem perna (matriz pulada aparece com o nome nu) dá ausente: falha fechada. Provado também por `test_s1_pernas_da_matriz_da_mutacao_do_1447`.
- A2: corrigido para S2 e S3 (`tests/test_suite_partes.py:574` lê o topo e id com dígito; o teste novo prova as duas). A parte (b) da correção pedida virou a leitura do topo, que cobre o mesmo caso. O `jobs_do_diario` (`:892`) ficou com `[a-z-]+`: só localiza o passo a executar, id diferente dá erro no teste (falha fechada); sem efeito de segurança.
- A3: aberto, recomendado, não explorável (sem mudança no delta).

## Achados
- A3 (recomendado) .github/workflows/ci.yml:828 · não explorável: spec com nome fora de `[A-Za-z0-9._-]` ou em subpasta é descartada em silêncio e a perna vazia passa; o autor ganharia o mesmo omitindo a spec, e o diario.yml roda todas. Melhor: listar e reprovar o nome descartado.
- A4 (bloqueante) tests/test_suite_partes.py:578 · a linha do id do job só casa `  <id>:` seguido de quebra; id com comentário na linha, entre aspas ou com espaço final cola no bloco anterior: logo após `mutacao`, um job que roda o forge-mutante passa na F6 (S4 a S6). Dimensão nova da matriz: forma da linha do id.

## Sondas
- S4 · ci.yml com `  mutacao2: # extra` (passo `bin/forge-mutante tests/mutantes/*.json`) antes de `  agregador:`, lido por `quem_roda_o_mutante` · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']
- S5 · o mesmo com a linha do id `  "mutacao2":` · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']
- S6 · o mesmo com a linha do id `  mutacao2: ` (espaço antes da quebra) · espera: ['mutacao', 'mutacao2'] · obtido: ['mutacao']

## Detalhe do A4
Evidência: `tests/test_suite_partes.py:578-579` partem o bloco de jobs em `^  [A-Za-z0-9_-]+:\n`; as três formas de S4 a S6 são válidas no YAML do Actions e não abrem bloco, então o job novo entra no texto do `mutacao` e a asserção de `:799` (`["mutacao"]`) passa. A contagem no texto inteiro que o A2 sugeria também não pegaria (o bloco colado conta para o `mutacao`: 3 = 3). Caminho: um PR ou agente acrescenta, logo após `mutacao`, um job com comentário na linha do id (edição comum, não só adversária) que roda o forge-mutante; a guarda F6 não reprova. Ganho: mutação fora do job declarado (tempo de CI, quebra da decisão VEL-MUTACAO-NO-CI), sem segredo. Severidade baixa.

Correção mínima (conferida localmente: dá o mesmo resultado no ci.yml real e reprova S4, S5, S6 e o estilo de fluxo `  mutacao2: {runs-on: x, steps: [{run: bin/forge-mutante a.json}]}`): em `partir_o_ci`, partir em toda linha com dois espaços que não seja comentário, `re.split(r"(?m)^(?=  [^\s#])", resto)`, e ler o id com `re.match(r"  [\"']?([A-Za-z0-9_-]+)[\"']?\s*:", bloco)`; acrescentar S4, S5 e S6 ao `test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova`. Esforço P. Dono: autor do PR (teste de controle) ou qa-engineer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, sondas locais (`quem_roda_o_mutante` com o ci.yml alterado; `checks_ruins` com o PR 1447), as classes `FiacaoDoCI` e `ProvaDoCi` rodadas em a8be3edf (33 testes, OK), `gh pr checks`. Ausentes no PATH (lacuna, R-CUSTO): zizmor, actionlint, gitleaks.
