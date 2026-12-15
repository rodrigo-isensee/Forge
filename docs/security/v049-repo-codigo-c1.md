---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: 04269e5c040591e68a6f17c9e86bd6bf03c71946
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (revalidação do PR 1533, modo de dois repositórios)

Etapa E1.2432, brief v049-security-engineer-522, Revisar-sha 04269e5c, volta E1.2380. Rodada anterior: b384603f (reprovado, A1 bloqueante), no git.

- ci: 04269e5c040591e68a6f17c9e86bd6bf03c71946 verde

Delta lido (`forge-check parecer delta`, escopo sem a base, o merge b0f3e443 fora): no domínio só `bin/forge-check` e `tests/test_parecer_delta.py`. Veredito: aprovado. Contagem: crítica 0, alta 0, média 0, baixa 0.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`), subprocesso git com caminho vindo de entrada (`--repo` e linha do pedido).

## Achados anteriores
- A1 (bloqueante, média): fechado. `bin/forge-check:5036` guarda `docs = raiz` antes da troca; `:5052` desliga a dispensa do QA quando as raízes diferem (`realpath`, `:5040`); `:5078` passa `docs` ao veredito, e `:2527` lê o aceite no disco da `--raiz` (`ref=None`, como o `pr`). Testes `DoisRepositorios` S1 e S2.
- A2 (recomendado, baixa): fechado. `:5054` chama `base_do_delta_em_dia(..., buscar=not dois)`; `:4672` sai com aviso antes do `fetch`. Teste S3.
- A3 (recomendado, baixa): fechado. `:5002` captura `ValueError` e recusa com rc 3. Teste do byte nulo.

## Sondas de variante (todas passaram, nada aberto)
Harness `CodigoEmOutroRepositorio`, repositórios descartáveis: V1a QA forjado no código pela linha do pedido; V1b `--repo` por link simbólico para subpasta do código; V1c QA forjado no código mais um QA legítimo na `--raiz`. Nos três casos, `no dominio: "tests/test_app.py"`, sem `dispensado:` (falha fechada: nenhuma dispensa em dois repositórios). V2a aceite forjado commitado no código pela linha; V2b aceite só na árvore do código; V2c aceite da `--raiz` com `commit:` errado e o certo forjado no código. Nos três, `revalida: sim (este parecer barrou`. V3a `core.sshCommand` e `credential.helper` hostis pelo `--repo`; V3b `remote.origin.uploadpack` pela linha num parecer de segurança. Nos dois, nenhuma marca criada e o aviso "não busca a base". V4 é o AQ-5: `commit:` num commit só de parecer do código dá `revalida: sim (... (AQ-5))`.

## AQ-5 no repositório do código
A justificativa do PR se sustenta. `commit_de_pareceres_paralelos` (`:2536`, via `so_de_parecer`, `:3270`) lê só a forma do commit (`diff-tree` dos nomes), não o conteúdo de parecer algum, e só acrescenta barreira: o resultado verdadeiro devolve `commit` e motivo, e o falso cai no `commit_vale`, o mesmo de antes. Um commit forjado no código pode no máximo forçar a revalidação (V4), nunca dispensá-la. A sugestão de sha impressa é só uma dica. O `branch_dos_pareceres`, que fica fora do delta e não mudou, lê `branch:` de pareceres no código. Ele só escolhe entre a base do fluxo e nenhuma base, e sem base o diff literal é mais estrito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, `tests.test_parecer_delta` local (17 ok) e as 9 sondas de variante acima. A suíte inteira é o CI do Revisar-sha (run 49664827872, todo verde); a catraca espera o rótulo. As varreduras de segredo e de análise estática não se aplicam: o delta não tem segredo nem dependência.
